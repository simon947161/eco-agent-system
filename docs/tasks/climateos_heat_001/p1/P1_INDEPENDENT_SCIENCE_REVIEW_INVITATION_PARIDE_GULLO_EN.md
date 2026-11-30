To: parigul@sdu.dk

Subject: Invitation to review heat-pump COP and exergy accounting in ClimateOS HEAT–001 P1

Dear Professor Gullo,

Your work on exergy losses in heat pumps that recover surplus heat for district heating prompted us to invite you to review a specific result from ClimateOS HEAT–001 P1. In our synthetic comparison, a waste-heat network uses less primary energy than an on-site air-source heat pump under the central assumptions. When we lower both the source temperature and the assumed cycle efficiency, the ranking reverses. We would value your judgment on how much of that reversal the calculations can attribute to each change.

The study compares systems that must deliver the same space-heating and domestic hot-water service hour by hour. All inputs are synthetic. The Founder has accepted the P1 energy ledger, reproducibility tests and identification of counterexamples. Independent scientific review is **PENDING**, and the project remains at P1. The review baseline is the accepted HEAD of Draft PR #179, `5a2039a2753142b2eb17665da2dba6c4a8648b14`. [Review outline in Chinese, fixed version](https://github.com/simon947161/eco-agent-system/blob/a9998d53349bc04592b9dee350e7eb56156791a3/docs/tasks/climateos_heat_001/p1/P1_INDEPENDENT_SCIENCE_REVIEW_OUTLINE_CN.md) · [Accepted commit](https://github.com/simon947161/eco-agent-system/commit/5a2039a2753142b2eb17665da2dba6c4a8648b14)

If you are willing to review the work, three questions would be particularly helpful.

1. **Heat-pump COP.** For an operating hour of your choice, does condenser heat divided by compressor electricity agree with the reported heating COP? Are the evaporating and condensing temperatures, including the assumed heat-exchanger approach temperatures, appropriate for the Carnot bound? Circulation-pump electricity is metered separately and contributes to system energy use.
2. **Cycle exergy destruction.** Using the reference environment of 293.15 K, can you reproduce the reported destruction from cold-side heat exergy plus compressor work minus hot-side heat exergy? We would particularly welcome a check of the temperature chosen for each heat transfer and the sign of the cold-side term when the on-site air-source unit operates below the reference temperature.
3. **Source temperature versus cycle efficiency.** For the longer network layout, the annual primary-energy difference relative to the on-site heat pump changes from **−206.84 to +192.44 MWh**. The archived cases allow a two-step comparison: first lower source supply temperature from 40 to 25 °C with the fraction of Carnot COP held at 0.49, then lower that fraction from 0.49 to 0.34 at 25 °C. How much does each step change the difference, and what can we conclude about a temperature–efficiency interaction from the available cases? [Paired comparisons at the accepted commit](https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_PAIRED_CONTROL_REVIEW_CN.md)

A review of even one question would be welcome. You can reply directly to this email or post findings suitable for public discussion on [Issue #176](https://github.com/simon947161/eco-agent-system/issues/176). For a recalculation, please identify the commit, case, system and UTC hour or annual interval, then give your equation or method, the meter values used, and your result alongside the archived value, with units. If you reproduce the arithmetic but disagree with a boundary or assumption, please identify it and explain which conclusion it affects. We will record that objection as a review finding.

If you choose to participate, please also disclose any relationship you consider relevant to this assessment, such as research funding, equipment partnerships, consulting, licensing or collaboration with the project team. A brief statement is sufficient, and you are welcome to disclose privately by email.

Thank you for considering the invitation.

Kind regards,  
ClimateOS HEAT–001 Project Team
