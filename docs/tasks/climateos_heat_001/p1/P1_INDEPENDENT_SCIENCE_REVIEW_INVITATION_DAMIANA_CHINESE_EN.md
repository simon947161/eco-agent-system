To: damiana.chinese@uniud.it

Subject: Independent review invitation: when do the carbon and cost advantages of waste-heat recovery reverse?

Dear Professor Chinese,

Your research comparing stand-alone heating with industrial excess-heat recovery networks prompted us to invite you to review two results from ClimateOS HEAT–001 P1. In our synthetic study, a waste-heat network has lower operating emissions and a lower cost of delivered heat than a stand-alone gas boiler in the central case. Each advantage reverses in a different stress case. We would value your independent assessment of where each comparison crosses zero and which assumptions determine that result.

The comparison is between the longer, offset network layout (T) and the stand-alone boiler (R0). Both must deliver the same space-heating and domestic hot-water service, at the required temperatures, in every hour. All inputs are synthetic. The Founder has accepted the P1 accounting, reproducibility tests and identification of counterexamples. Independent scientific review remains **PENDING**, and the project remains at P1. The accepted HEAD of Draft PR #179 is `5a2039a2753142b2eb17665da2dba6c4a8648b14`. [Chinese review outline, fixed version](https://github.com/simon947161/eco-agent-system/blob/a9998d53349bc04592b9dee350e7eb56156791a3/docs/tasks/climateos_heat_001/p1/P1_INDEPENDENT_SCIENCE_REVIEW_OUTLINE_CN.md) · [Accepted commit](https://github.com/simon947161/eco-agent-system/commit/5a2039a2753142b2eb17665da2dba6c4a8648b14)

We suggest three checks. Throughout, the reported difference is **T minus R0**.

1. **Annual operating emissions.** Raising the electricity emissions factor from 0.40 to 0.99 kg CO₂e/kWh changes the reported difference from **−113.55 to +3.49 t CO₂e/year**. With dispatch and the fuel emissions factor held fixed, can you reproduce the break-even electricity factor of approximately **0.9724 kg CO₂e/kWh**? One direct check is to divide the avoided boiler-fuel emissions, after accounting for the network’s backup gas use, by the additional purchased electricity, including compressor and circulation-pump consumption.
2. **Levelized cost of delivered heat.** The reported cost difference changes from **−5.53 to +112.68 AUD/MWh** in a stress case that raises the electricity price from 0.16 to 0.34 AUD/kWh, trench cost from 700 to 2,200 AUD/m, and the real discount rate from 5% to 9%. Can you reproduce both values using the same delivered-heat denominator and including backup boiler capital and maintenance? Since several assumptions change together, we would particularly value your view on whether the evidence supports a threshold for any one of them, and what must be held fixed to calculate it.
3. **Operating emissions and partial life-cycle emissions.** Please check the annual operating result separately from the 20-year calculation, which repeats the synthetic operating year and adds assumed one-time manufacturing emissions for boilers, heat pumps, pipes and storage. Does including manufacture shift the carbon break-even point? Please flag any double counting, and any conclusion that depends on omitted items such as refrigerant leakage, upstream fuel emissions, replacements or end of life. [Versioned inputs](https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_SYNTHETIC_INPUTS.json) · [Machine-readable results](https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/results/P1_ENERGY_EXERGY_CARBON_LEDGER.json)

A review of any one of these questions would be welcome. You may reply directly to this email or post findings suitable for public discussion on [Issue #176](https://github.com/simon947161/eco-agent-system/issues/176). For a recalculation, please identify the commit and scenario, the inputs and equation you used, and your result alongside the archived value, with units. If the arithmetic reproduces but you disagree with the comparator, system boundary or interpretation, please identify the assumption and the conclusion it affects. We will record substantive objections as review findings.

If you choose to participate, please disclose any funding, consulting, assessment-tool interests or collaboration with the project team that you consider relevant. A brief statement is sufficient, and you are welcome to provide it privately by email.

Thank you for considering the invitation.

Kind regards,  
ClimateOS HEAT–001 Project Team
