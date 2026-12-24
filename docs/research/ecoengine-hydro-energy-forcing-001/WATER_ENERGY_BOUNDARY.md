# Proposed control volumes · no closure calculated

## Water

Future plot with surveyed horizontal polygon area A m² and fixed lower plane z_b below a measured rooting profile. Neither A nor z_b has been established. Use [t0,t1) with synchronous endpoint observations. Include canopy interception, snow water equivalent, ponding and unsaturated soil liquid/ice above the plane without double counting. Exclude deep groundwater; upward capillary exchange must be measured separately. No river routed through the plot assumed without proof.

ΔS = S(t1) − S(t0) = P + I + L_in + U − ET_actual − Q_out − D − L_out.

All terms mm over A and the same interval. P includes snow once, melt internal. I is delivered irrigation, L lateral exchanges excluding surface outlet Q_out, U upward bottom flux, D downward bottom flux. Include imported run-on in L_in. ET_actual includes interception evaporation, transpiration, soil evaporation and sublimation, balance condensation consistently. No unobserved exchange is zero. Gross terms are nonnegative under these directions.

- P has station and model context only; areal input unknown. I, L, U, Q, D and ET_actual missing for the plot. Reference grass ET0 measures atmospheric demand under reference conditions, not ET_actual.
- For a measured profile, layer water depth = volumetric fraction × documented layer thickness in m × 1000. Sum disjoint representative layers with known spatial weights, coarse-fragment basis and phase. Need endpoints, not monthly averages of model soil moisture. Snowfall depth is not snow stock or liquid equivalent.
- A nested catchment would require a different polygon, routed channel/groundwater stores and matching boundary fluxes. Integrate discharge m³/s over actual seconds and multiply by 1000/A only for that delineated contributing area. Do not count stream baseflow again as deep drainage. No such conversion applied to 410033.

## Energy

Separate future instrumented surface patch with time-varying tower footprint mapped to land cover, radiometer field of view, canopy and snow, down to a documented heat-flux plate plane. Define [t0,t1) in UTC. Rn = SW↓ − SW↑ + LW↓ − LW↑ positive net inward. Rn = H + LE + G + ΔE/Δt + Adv + Export. H and LE upward positive; G downward across the lower boundary; Adv net horizontal outward transport; Export other net losses including managed transport. ΔE/Δt positive storage gain in air, biomass, snow and material above the plate including phase changes. Avoid counting plate-to-surface correction again in storage.

Only incoming shortwave model context sought. Reflected shortwave, both longwave components, measured Rn, H, LE, G, storage, advection and exports have no matched evidence. A mean W/m² over Δt seconds gives flux × Δt / 10⁶ MJ/m². Sum only complete intervals. LE integrated in J/m² divided by appropriate temperature/phase dependent latent heat J/kg yields kg/m² (liquid-equivalent mm), subject to identical footprints, sign, phase and vapour terms. No fixed latent heat or ET0 substitution.

Both budgets are underdetermined. Require instrument calibration, QC flags, gap history, clock alignment, footprint weights, endpoint covariance, snow/terrain and sampling uncertainty. Propagate joint errors including correlated model inputs. A residual combines measurement, missing term and boundary errors; it cannot identify a particular flux. No residual allocation or tuning.

## Future design only

Separately preregister an intersection of complete P labels and contiguous subperiods. Hold geometry, independently measured initial state, other drivers and model version constant, swap only documented station vs grid P sequences and compare input timing and storage sensitivity. Gaps break sequences; restart only on observed states. Require authorized representative spatial mapping and verified time windows before any run. No automatic temperature offset or scaling by the cumulative P ratio.
