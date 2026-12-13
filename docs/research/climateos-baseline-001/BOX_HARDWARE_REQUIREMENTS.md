# ClimateOS Box — supplier-neutral hardware and interface requirements

## Strategic position
Buy mature certified equipment or partner/customize to meet a measured need. ClimateOS effort belongs in open acquisition interfaces, raw-data/QC, edge architecture, Eco Engine, DESF, possibility-computing and local decision support. This document is not procurement authorization; no quote, cost, purchase, vendor contact, or proprietary disclosure occurred.

## Required acceptance fields

1. **Sensors/configuration:** per-sensor make/model, measurand, range, accuracy/uncertainty, response, calibration traceability, siting/height, maintenance and environmental protection. No “multi-parameter” claim substitutes for a signed sensor bill of materials.
2. **Data export:** raw and calibrated values, units, UTC timestamps, monotonic sequence, sensor ID, location/geometry, QC flags, calibration/version, firmware, sampling interval and missing/error codes. Bulk export and documented API; no platform lock-in or interpretation-only dashboards.
3. **Interfaces:** documented serial/Ethernet/USB or IP interface; support a vendor-neutral protocol such as MQTT/HTTPS/CSV/JSON or Modbus where appropriate; open local API/schema; selectable local-only and outbound network modes. Confirm all protocols from actual manual, not marketing assumptions.
4. **Edge:** signed software updates, secure boot where supported, encrypted transport/storage, least privilege, local queue/backfill, watchdog, clock sync, power-loss recovery, auditable logs, resource ceilings, offline operation and operator-visible stale/health state.
5. **Governance:** data ownership/export and retention rights, cybersecurity documentation, vulnerability/patch process, support lifetime, warranty, replacement/calibration, environmental installation needs and total operating burden.
6. **Acceptance test:** compare raw device export with API and local archive; verify units/time zone/QC, loss/recovery, duplicate/out-of-order samples, calibration event, disconnected-network buffer, hash/provenance, and rollback. No automated governance action.

## Candidate: Zhice Yunlian ZC-QXZ-009
Manufacturer public page describes a configurable research weather station with pole/tripod/radiation-shield layouts, configured 4G/satellite communication and solar field power; final sensor and accessory configuration is quotation-specific. Candidate only. Public product page: https://www.zhiceyunlian.com/en/products/research-weather-station/ . Exact sensor bill, calibration, API/protocol, raw export, security, licensing, certification, maintenance, price, and Australian support are **not yet independently verified**. Do not treat platform connectivity as an open interface.

## Boundaries
No procurement or supplier communication. Do not disclose unpublished inventions or patent designs. Future comparison should collect publicly available manuals/quotes through Simon only if a decision or signed agreement requires it; no credential or secret in GitHub.
