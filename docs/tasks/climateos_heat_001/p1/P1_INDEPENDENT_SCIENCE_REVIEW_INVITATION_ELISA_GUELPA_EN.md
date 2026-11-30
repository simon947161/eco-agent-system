To: elisa.guelpa@polito.it

Subject: Independent review invitation: pipe losses, pumping electricity and storage location in ClimateOS HEAT–001 P1

Dear Professor Guelpa,

Your work on the hydraulic and thermal behaviour of district heating networks prompted us to invite you to review a result from ClimateOS HEAT–001 P1. In two synthetic network layouts, moving the same storage tank from the heat-pump node (C) to the building (B) lowers peak thermal power at the hot-main inlet by 90 kW, yet increases the heat entering that main over the year by about 4 MWh. We would value your assessment of whether both changes can be reconstructed from the same hourly meter series and explained by the change in heat flow.

All inputs are synthetic. The Founder has accepted the P1 energy ledger, reproducibility tests and identification of counterexamples. Independent scientific review remains **PENDING**, and the project remains at P1. The review baseline is the accepted HEAD of Draft PR #179, `5a2039a2753142b2eb17665da2dba6c4a8648b14`. [Chinese review outline, fixed version](https://github.com/simon947161/eco-agent-system/blob/a9998d53349bc04592b9dee350e7eb56156791a3/docs/tasks/climateos_heat_001/p1/P1_INDEPENDENT_SCIENCE_REVIEW_OUTLINE_CN.md) · [Accepted commit](https://github.com/simon947161/eco-agent-system/commit/5a2039a2753142b2eb17665da2dba6c4a8648b14)

Three checks would be particularly helpful.

1. **Peak power and annual heat at the same meter.** For each tank position, please take the maximum hourly inlet power and sum the inlet energy across all 8,760 hours. In the compact layout, the reported peak falls from **279.82 to 189.82 kW**, while annual inlet heat rises from **881.126 to 885.210 MWh**. In the offset layout, the corresponding values are **279.14 to 189.14 kW** and **901.262 to 905.222 MWh**. Do both differences reproduce when the comparison uses the same pipe inlet, hourly building services and starting and ending tank inventories? With the tank at B, charging heat crosses the main and discharge serves the building locally. Is that change of path sufficient to explain the readings?
2. **Pipe heat losses.** Can you reconcile inlet heat with building-side delivery and pipe losses, keeping tank standing losses separate? We would welcome your judgment on the use of fixed supply and return temperatures and on how omitted pipe thermal inertia limits the interpretation of an hourly peak.
3. **Pumping electricity.** Can you recover the electricity used by the low- and high-temperature circulation pumps from the assumed pressure drops, circulated volumes and pump efficiencies? In particular, does the ledger count the supply and return paths once each and keep pump electricity distinct from the thermal energy crossing the hot-main inlet?

The archived central hourly file contains the C-side tank case. To export the B-side tank hours for comparison, run `python -B docs/tasks/climateos_heat_001/p1/spatial_controls.py --out replay-controls --hourly tank_at_B` from the repository root at the accepted commit. [Central hourly meters](https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/results/P1_HOURLY_central.csv.gz) · [Paired results and replay instructions](https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_PAIRED_CONTROL_REVIEW_CN.md)

A check of even one layout would be welcome. You may reply directly to this email or post findings suitable for public discussion on [Issue #176](https://github.com/simon947161/eco-agent-system/issues/176). For a recalculation, please identify the commit, layout, tank position and meter, then give the UTC hour of each peak, your annual sum, and any difference from the archived values, with units. If the arithmetic reproduces but you question the metering boundary or a physical assumption, please identify the objection and which conclusion it affects. We will record it as a review finding.

If you choose to participate, please also disclose any research funding, consulting, commercial contracts or collaboration with the project team that you consider relevant. A brief statement is sufficient, and you are welcome to provide it privately by email.

Thank you for considering the invitation.

Kind regards,  
ClimateOS HEAT–001 Project Team
