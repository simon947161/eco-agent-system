# GPU01 read-only diagnosis — evidence boundary

## Actual observations

Executor: Codex. Host identity read as `DELL-DORA`; target is the Founder's GPU01 at Tumut. An authorized GPU01 connection was unavailable. The host guard actually returned `HOST_ACCESS_BLOCKED` before hardware queries. See [machine-readable boundary](evidence/host_boundary.json). No DORA or Council hardware, events, disks or scheduler were substituted. No remote connection, elevation, restart, stress test, chassis opening or electrical action was attempted.

The user reports Windows recovery completed. This is a **reported condition**, not measured GPU01 health and not a root-cause diagnosis. The RTX5060 designation comes from [#219](https://github.com/simon947161/eco-agent-system/issues/219), not this execution's inventory.

| Requested evidence | Result this run | What is needed later, read-only |
|---|---|---|
| Incident time, timezone, boot/shutdown timeline | NOT_OBSERVED | Owner's approximate incident interval; UTC plus local timestamps and timezone |
| 41 / 6008 / 1074 / boot / bugcheck | NOT_OBSERVED | Provider-qualified metadata and selected numeric fields; no full private event export |
| WHEA / thermal / storage / dump failure | NOT_OBSERVED | Existing events around the same interval; present temperature is not past thermal evidence |
| OS reinstall and retention | NOT_OBSERVED | InstallDate, oldest retained event, log size/mode and clear events; reinstall may destroy the relevant period |
| CPU/GPU/RAM/OS inventory | NOT_OBSERVED | Model and capacity only; omit serials, device IDs and usernames |
| SSD health, wear, errors | NOT_OBSERVED | Supported existing reliability counters; unsupported/denied is UNKNOWN, not healthy |
| PSU model, rating and age | UNKNOWN | Existing invoice/specification only; no chassis opening; nominal rating is not wall power |
| UPS/router/other-device coincident outage | UNKNOWN | Existing owner records only, without access to other equipment |
| OS recovery / power plans | NOT_OBSERVED | Read existing settings; no modifications |
| BIOS AC return, watchdog | UNKNOWN | Existing documentation only; no reboot/BIOS inspection or changes |

## Competing hypotheses, not findings

| Hypothesis | Supporting evidence that would discriminate | Why it cannot currently be selected |
|---|---|---|
| Grid or building supply interruption | Coincident existing UPS input-loss log or other authorized device timeline | No such records observed |
| PSU/transient problem | Repeatable time-correlated hardware evidence, documented PSU/load compatibility | Event41 alone does not separate PSU, supply, hang or crash |
| Thermal protection | Pre-incident thermal/throttling events or existing telemetry, with time alignment | A later cool GPU does not exclude overheating |
| OS/driver crash | Bugcheck1001, nonzero41 code, existing dump metadata | Zero or missing code can also mean crash information was not written |
| Storage/controller problem | Related disk/NVMe/WHEA/volmgr errors with timeline | Current SMART alone cannot establish causation |
| User/planned restart | User32 1074 and normal shutdown/boot sequence | No timeline observed |

**Conclusion: UNDETERMINED.** Microsoft documents [Event41's limited meaning](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/event-id-41-restart) and [provider-specific reboot events](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-unexpected-reboots-system-event-logs). Missing events after reinstall, retention rollover or write failure cannot exclude a hypothesis. No probability ranking is justified.

## Safe local command handoff, not a request to change systems

[gpu01_readonly.ps1](gpu01_readonly.ps1) is supplied for an ordinary-user, authorized GPU01 session only. Run in an already permitted PowerShell context; do not change execution policy, install tools or elevate if access is denied.

```powershell
.\gpu01_readonly.ps1 -Days 7
```

The script checks the literal host name first, bounds the query to 1–14 days and at most 300 matching System events, emits metadata rather than Message/XML, reads existing CIM/storage/power settings, and optionally queries installed `nvidia-smi`. If host naming differs, stop and verify ownership; do not edit the guard just to get output. The cap can omit older events; narrow to the known incident window in a separately reviewed read-only revision if necessary. `powercfg` names may be locally customized; the owner must review output before sharing. Do not publish full logs, dump files, serials, credentials, local addresses or Council information. An access denial remains a blocker; no automatic escalation.

Only syntax and the **wrong-host refusal path** are verified here. GPU01 query availability, command results and completeness remain untested. Thermal events are provider/version-dependent; absence from this bounded selection is not a thermal-health certificate.
