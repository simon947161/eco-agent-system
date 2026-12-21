<# GPU01-only read-only collection. Run as ordinary user, never elevate on denial.
   Output is a redacted summary, but owner review is still required before sharing.
   This script has not collected GPU01 logs in this execution. #>
[CmdletBinding()]
param([ValidateRange(1,14)][int]$Days = 7)
$ErrorActionPreference = 'Stop'
$observed = [DateTimeOffset]::UtcNow.ToString('o')
if ([Environment]::MachineName -ine 'GPU01') {
    [pscustomobject]@{status='HOST_ACCESS_BLOCKED';target='GPU01';actual_host_matches=$false;observed_utc=$observed;hardware_queries_executed=0} | ConvertTo-Json
    exit 3
}
$receipt = [ordered]@{status='PARTIAL_READ_ONLY';target='GPU01';observed_utc=$observed;window_days=$Days;timezone=(Get-TimeZone).Id;queries=@();psu='UNKNOWN unless existing invoice/document confirms';bios_ac_recovery='UNKNOWN: do not change or reboot';cause='UNDETERMINED'}
function Read-Section([string]$Name,[scriptblock]$Query) {
    try { $value=& $Query; $script:receipt.queries += [pscustomobject]@{section=$Name;status='READ';result=@($value)} }
    catch { $script:receipt.queries += [pscustomobject]@{section=$Name;status='UNAVAILABLE_OR_ACCESS_BLOCKED';error_type=$_.Exception.GetType().Name} }
}
Read-Section 'os_inventory' {
    Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,InstallDate,LastBootUpTime
    Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model,TotalPhysicalMemory
    Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
    Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion
}
Read-Section 'log_retention' {
    Get-WinEvent -ListLog System | Select-Object IsEnabled,LogMode,MaximumSizeInBytes,RecordCount,IsLogFull
    Get-WinEvent -LogName System -Oldest -MaxEvents 1 | Select-Object @{N='oldest_utc';E={$_.TimeCreated.ToUniversalTime().ToString('o')}},Id,ProviderName
}
Read-Section 'bounded_event_metadata' {
    $ids=12,13,19,37,41,46,86,125,1001,1074,6005,6006,6008,6009,104,1,17,18,20,47,55,129,153,157,7,51
    $rows=Get-WinEvent -FilterHashtable @{LogName='System';StartTime=(Get-Date).AddDays(-$Days);Id=$ids} -MaxEvents 300
    $providers='Kernel-Power|Kernel-General|Kernel-Processor-Power|EventLog|User32|WHEA|WER-SystemErrorReporting|BugCheck|volmgr|disk|storahci|stornvme|Ntfs|Thermal|WindowsUpdateClient'
    foreach($row in $rows) {
        if($row.ProviderName -notmatch $providers){continue}
        $summary=[ordered]@{utc=$row.TimeCreated.ToUniversalTime().ToString('o');local=$row.TimeCreated.ToString('o');id=$row.Id;provider=$row.ProviderName;level=$row.LevelDisplayName;record_id=$row.RecordId}
        # Never emit Message, user, machine, path, device IDs or the entire XML.
        if($row.Id -eq 41 -and $row.ProviderName -match 'Kernel-Power') {
            [xml]$eventXml=$row.ToXml()
            foreach($field in $eventXml.Event.EventData.Data) {
                if($field.Name -in 'BugcheckCode','PowerButtonTimestamp','SleepInProgress','BootAppStatus') { $summary[$field.Name]=[string]$field.'#text' }
            }
        }
        [pscustomobject]$summary
    }
}
Read-Section 'disk_health_without_identifiers' {
    $drives=@(Get-PhysicalDisk)
    foreach($drive in $drives) {
        [pscustomobject]@{media=$drive.MediaType;bus=$drive.BusType;size_bytes=$drive.Size;health=$drive.HealthStatus;operational=[string]$drive.OperationalStatus}
        $drive | Get-StorageReliabilityCounter | Select-Object Temperature,TemperatureMax,Wear,PowerOnHours,ReadErrorsTotal,ReadErrorsUncorrected,WriteErrorsTotal,WriteErrorsUncorrected
    }
}
Read-Section 'recovery_settings' {
    Get-CimInstance Win32_OSRecoveryConfiguration | Select-Object AutoReboot,DebugInfoType,WriteDebugInfo,WriteToSystemLog,OverwriteExistingDebugFile
}
Read-Section 'existing_power_settings' {
    # Standard built-in power configuration reads; GUIDs describe plans, not people.
    powercfg /getactivescheme
    powercfg /query SCHEME_CURRENT SUB_SLEEP
    powercfg /query SCHEME_CURRENT SUB_BUTTONS
}
Read-Section 'current_gpu_telemetry_optional' {
    $nvidia=Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if(-not $nvidia){throw 'OPTIONAL_TOOL_NOT_INSTALLED'}
    & $nvidia.Source --query-gpu=name,temperature.gpu,power.draw --format=csv,noheader,nounits
    if($LASTEXITCODE -ne 0){throw 'GPU_QUERY_FAILED'}
}
$receipt.notes=@('Event 41 alone does not determine cause.','Missing/truncated logs or reinstall prevent retrospective exclusion.','PowerOnHours/SMART health and present GPU temperature do not establish pre-crash health or wall power.','Event cap 300; owner may narrow the existing incident window. No broad export.','No system changes, elevation, installation, restart, stress test or electrical action.')
$receipt | ConvertTo-Json -Depth 8

