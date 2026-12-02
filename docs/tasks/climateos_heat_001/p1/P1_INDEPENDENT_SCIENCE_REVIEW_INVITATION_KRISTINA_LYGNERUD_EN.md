To: kristina.lygnerud@energy.lth.se

Subject: Independent review invitation: loss of heat-recovery rights versus plant closure in ClimateOS HEAT–001 P1

Dear Professor Lygnerud,

Your study of supply interruptions in 107 Swedish industrial excess-heat recovery cases prompted us to invite you to review a distinction in our synthetic heating-network study. A network can lose access to recoverable heat while the factory continues operating. It can also lose its source because the factory closes. Both events can leave customers dependent on backup heat, but they have different implications for where energy crosses the system boundary and which costs remain.

ClimateOS HEAT–001 P1 compares a waste-heat network with a stand-alone gas boiler serving the same hourly space-heating and domestic hot-water demand. All inputs are synthetic. The archived loss-of-access case assumes the factory continues producing and releasing heat at its original outlet. Factory closure is a separate counterfactual for which we report no calculated result. We would welcome your judgment on which conclusions from the first case can carry over to the second.

The Founder has accepted the P1 energy accounting, reproducibility tests and identification of counterexamples. Independent scientific review remains **PENDING**, and the project remains at P1. The review baseline is the accepted HEAD of Draft PR #179, `5a2039a2753142b2eb17665da2dba6c4a8648b14`. [Chinese review outline, fixed version](https://github.com/simon947161/eco-agent-system/blob/a9998d53349bc04592b9dee350e7eb56156791a3/docs/tasks/climateos_heat_001/p1/P1_INDEPENDENT_SCIENCE_REVIEW_OUTLINE_CN.md) · [Accepted commit](https://github.com/simon947161/eco-agent-system/commit/5a2039a2753142b2eb17665da2dba6c4a8648b14)

We would particularly value your assessment of four questions.

1. **Energy boundary.** When recovery rights are lost, does the hourly ledger correctly show zero heat extraction and continued discharge at the factory outlet? If production ceases, which source and discharge entries should disappear, and which assumptions about the building’s demand can reasonably be retained?
2. **Backup boiler cost.** In each case, which costs depend on keeping boiler capacity available, and which arise only when the boiler runs? Please check whether the comparison counts boiler capital, maintenance and fuel consistently in the network and stand-alone systems. We would also welcome your view on how a temporary interruption and permanent closure change the interpretation of those costs.
3. **Unmet service.** In the archived July loss-of-access test, limiting backup capacity to 1 kW triggers `UNMET_SERVICE`. Does the hourly test identify the shortfall against the required heat quantity and temperature? Should that case be excluded from any cost or emissions comparison that assumes equal service?
4. **Cost of the existing network.** When heat recovery is unavailable for the entire synthetic year, the archived network cases return to the stand-alone boiler’s operating primary-energy use. Their reported levelized heat costs are still 125.67 AUD/MWh for the compact layout and 140.25 AUD/MWh for the offset layout, compared with 95.83 AUD/MWh for the stand-alone boiler. Can you reconcile what remains in those figures? For a decision taken after closure, which amounts are sunk investment, which are continuing obligations, and which future costs could be avoided? [Archived interruption cases and cost results](https://github.com/simon947161/eco-agent-system/blob/5a2039a2753142b2eb17665da2dba6c4a8648b14/docs/tasks/climateos_heat_001/p1/P1_PAIRED_CONTROL_REVIEW_CN.md)

A review of any one question would be welcome. You may reply directly to this email or post findings suitable for public discussion on [Issue #176](https://github.com/simon947161/eco-agent-system/issues/176). For a recalculation, please identify the commit, scenario, comparator and period, then give the meter or cost entries used, your method, and your result alongside the archived value, with units. For an objection, please identify the assumption you dispute and the conclusion it affects. A reasoned finding that the evidence cannot support a conclusion about closure would itself be valuable.

If you choose to participate, please disclose any funding, advisory or consulting relationships, client interests, or collaboration with the project team that you consider relevant. A brief statement is sufficient, and you are welcome to provide it privately by email.

Thank you for considering the invitation.

Kind regards,  
ClimateOS HEAT–001 Project Team
