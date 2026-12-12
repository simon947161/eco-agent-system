# Evidence and scientific interface matrix (A/B + HEAT handover)

Evidence convention: VERIFIED_DOC means official product documentation/metadata was read; it does not mean bytes were ingested. BLOCKED_SAMPLE means no observation file acquired. SYNTHETIC_TEST is only a package unit-test fixture. No measured environmental sample is included.

## A — VERNIER-AU-001

| Resource | Audited evidence / variable and scale | Licence/status | Four-site conclusion |
|---|---|---|---|
| Vernier paper/repo/model card | HRRR ~3 km inputs plus terrain/OlmoEarth embedding; predicts 2 m T/Td and 10 m wind; not precipitation. Reported MAE gains 59% wind, 26% T, 38% Td are validation in HRRR domain, not Australian scores or a generic 100 m accuracy guarantee. WindNinja terrain/mass prior and lapse/moisture corrections plus learned residual; spatial/spectral loss. | Code/model/data terms differ. OlmoEarth Artifact License restricts downstream use; inspect before weights/embeddings. | HRRR is North America only. Dinner Plain, Batlow, Tumut and Wagga require Australian forcing, terrain and independent validation. Research only; no inference. |
| ACCESS / independent AWS | ACCESS-C candidate ~1.5 km; registration required. AWS are point observations with station metadata/QC. Units/intervals vary by variable/product. | Per-product terms and station QC required. Not fetched. | Candidate inputs/evaluation, not connected. Need aligned times, station history and elevation. |
| DEM | Elevation/aspect/slope needed for terrain prior. Candidate GA 3-second DEM-S (CC BY 3.0) or Copernicus GLO-30; not acquired. | Verify exact product licence and vertical datum/resolution. | Static terrain prior cannot create atmospheric observations. |
| Scale/compute | Deterministic checkpoint ~1.0 GB; probabilistic ~1.1 GB, six cited (~6.6 GB). Dataset ~525 GB, static terrain/embeddings ~394 GB; training uses 8×H100; 40 km inference example ~6 GB VRAM. | Not downloaded. | Current GPU ~8.15 GiB with ~2.55 GiB already occupied; ~5.6 GiB free at snapshot. Unsafe margin for cited inference. No model run. |

Sources: [Vernier repo](https://github.com/allenai/Vernier), [paper](https://arxiv.org/html/2611.39922), [model card](https://huggingface.co/allenai/vernier), [fixed upstream data docs](https://github.com/allenai/Vernier/blob/c1999f553ffc108ba8e8a21c04b562eacf1e01a8/docs/data.md), [WindNinja](https://firelab.github.io/windninja/howdoes/), [ACCESS data](https://www.bom.gov.au/nwp/doc/access/NWPData.shtml), [GA elevation](https://www.ga.gov.au/scientific-topics/national-location-information/digital-elevation-data).

## B — ATM-WATER-001

| Product/interface | Variable, equation, units and temporal/spatial meaning | Evidence/status and limitation |
|---|---|---|
| GA CORS/RINEX | Carrier phase; daily 30 s, hourly 30 s, high-rate 1 s/15 min products documented. | Archive licence CC BY 3.0 Australia. Availability/latency differs; station live status needs query. No receiver sample fetched. |
| GA COST / Ginan | ZTD (m), formal uncertainty (m), gradients; daily/hourly files and SFTP/S3 documented. Ginan is Apache-2.0 software, not observation licence. | Official documentation verified. Direct host DNS checks returned Access is denied; endpoint reachability unverified. No ZTD sequence or PWV computation. |
| Delay/PWV | ZTD=ZHD+ZWD; ZHD[m]=0.0022768 Ps[hPa]/(1−0.00266 cos(2φ)−0.00028 h[km]); PWV[kg m⁻²]=Π ZWD[m], Π=10⁶/(ρw Rv(k3/Tm+k2′)). 1 kg m⁻² = 1 mm water equivalent. Needs antenna-height pressure, station height/datum, latitude, weighted mean T and uncertainty. | Literature method; surface temperature as Tm proxy adds error. ZTD is column delay, not rain, cloud liquid water, near-surface humidity or flux. Not computed from real sample. |
| Candidate site match | Tumut: TMUT CORSnet, approximate town separation ~0.5 km. Wagga: WGGA documented station, ~1–2 km approximate. Batlow: no local confirmed station; TMUT ~25 km by town coordinates. Dinner Plain: OMEO appears in 2024–25 Vic GPSnet report but current status/location suitability unverified. | Rough town-to-station estimates, not surveyed distances. No claim any station is presently LIVE. Verify station logs, coordinates/height datum, receiver/antenna history and current availability. |

Sources: [GA GNSS data/site logs](https://www.ga.gov.au/scientific-topics/positioning-navigation/positioning-australia/geodesy/gnss-networks/data-and-site-logs), [GA tropospheric products](https://data.gnss.ga.gov.au/docs/home/products.html), [Ginan](https://github.com/GeoscienceAustralia/ginan), [Ginan docs](https://geoscienceaustralia.github.io/ginan/page.html?p=ginanUsage.index), [TMUT CORSnet](https://www.spatial.nsw.gov.au/surveying/corsnet-nsw/network_information/network_detail?result_220876_result_page=195), [WGGA details](https://www.nsw.gov.au/environment-land-and-water/surveying/corsnet/wagga_wagga_station_details), [ZTD/PWV review](https://amt.copernicus.org/articles/14/6379/2021/), [PWV method](https://amt.copernicus.org/articles/14/2529/2021/amt-14-2529-2021.pdf).

## HEAT-001 variable → formula → scale → evidence → interface

| Variable/link | Formula / unit | Support | Evidence class | Safe interface and boundary |
|---|---|---|---|---|
| Surface radiation | Rn=SW↓−SW↑+LW↓−LW↑ (W m⁻²); integrated J m⁻² | Pixels km–10s km, minutes–daily; radiometer point | Satellite flux/component or station observation with QC | EB/DESF only with all terms, albedo/emissivity and time integration. SWR alone is not Rn. |
| Surface energy | Rn+QF=H+LE+G+ΔS (W m⁻²) | Site/cell, hourly–seasonal | Requires flux/met/soil measurements or constrained estimate | EB/CarbonOS/WaterOS typed fluxes. No closure if terms missing. QF separately sourced; never inferred from LST. |
| Sensible/latent | H (W m⁻²); LE=λE; λ (J kg⁻¹), E (kg m⁻² s⁻¹) | Flux tower footprint, subhourly–daily | Eddy covariance or validated scheme; temperature/wind alone insufficient | DESF exchange ports require uncertainty and footprint. |
| Water column/rain | ZTD=ZHD+ZWD; PWV=Π·ZWD (kg m⁻² = mm); dW/dt=E−P−∇·Q | GNSS column vs satellite pixel; minutes/hourly; rain gauge point or radar grid | GNSS delay, rainfall independent gauge/radar/satellite | WaterOS/WHH distinct state variables. PWV is column storage, not precipitation or ET. Profiles and winds needed for moisture flux. |
| Evapotranspiration | LE=λET; time-integrated latent flux gives water depth | Flux-tower footprint / land grid; hourly–daily | Model estimate or flux observation | WaterOS/CarbonOS coupling needs land cover, energy and water lineage. NDVI/PWV alone cannot provide ET. |
| Soil/surface heat | G (W m⁻²); ΔS (J m⁻²); q=−k∇T (W m⁻²) | Soil profile cm–m, point/field, minutes–seasonal | Soil temperature/moisture, conductivity, heat capacity and depth | DESF soil field. AMSR surface moisture is not root-zone water and alone cannot specify conductivity. |
| Industrial heat/cooling tower | Q̇=ṁ cp (Ts−Tr) (W); tower latent loss needs psychrometric/water balance | Device piping/cell, seconds–hours | Actual flow, temperatures, fuel/electric meters and boundary required | HEAT/EB/WHH accepts measured or explicitly synthetic plant states. Satellite LST, GNSS PWV and regional weather do not identify plant output. |
| HVAC/cold store/hot water | Q̇=ṁ cp ΔT; electric power and COP are distinct | Plant/room, seconds–hours | Metered service/energy plus ambient boundary | HEAT P1 synthetic ledger remains frozen. New atmosphere data may only inform future ambient boundary after approval. |
| Global vs local heat | Global TW is spatial/time integrated power; facility/cell W or kW uses another boundary | Global average vs site | Consistent accounting and explicit aggregation | These data cannot revise HEAT 18.4 TW/46 TW dispute or 38°C/800°C statements. |

### HEAT provenance/freeze readback

PR #184 fixed L2 contract head 8d70dbe349c9d8667eb09b1f041136f7775a7eaf; PR #186 static audit 25d3abdb2fe66546a6bce8c4548f4fca33283b5a; PR #187 draft contract 10f739581eb03d0cac71b6a1e35c182a8be4e7a1, explicitly not computation authority. PR #190 synthetic daily ledger 8101d81be403ddaf45f7cbd9fe80081bf63baeb0; PR #191 synthetic spatial comparison 6bd7b640736ebe3d6dd0703bfa3dad04e9778e3d. #189 is an Issue, not a PR. #179 P1 accepted/frozen. #190/#191 are synthetic and not plant evidence. No HEAT frozen model, input or conclusion changed.

### Shared ClimateOS relationships

| System | Relationship |
|---|---|
| Eco Engine / DESF | Reuse typed Field and ModelPort; units, support, uncertainty, lineage and evidence type travel with states. This adds admission checks only. |
| Four-site map | Fixed research sites. ERA5 is a constrained reanalysis estimate, not ground truth. Preserve nulls, freshness/status and native cadence. |
| Relationship Explorer | Typed evidence and hypothesis relations; distinguish correlation from causal water→rain→soil→ET. |
| WHH / WaterOS | GNSS PWV and satellite moisture/rain constrain distinct column/precipitation/surface states; no moisture flux without profiles/winds. |
| CarbonOS / EB | Couple ET/latent heat and radiation via named surface-energy terms, units and uncertainty. |
| EDGE | Future offline-safe adapter target; this execution changes no production runtime. |
