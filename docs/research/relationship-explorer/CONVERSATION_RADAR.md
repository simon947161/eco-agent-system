# Conversation Radar / CRP — #216

## Knowledge points

- Existing four-site map, shared time state and fixed daily Git artifacts are sufficient for a usable offline exploratory panel; no new platform is needed.
- The December8 retrieval contains84 displayed UTC days through December1; four December1 maximum temperatures are missing. The archived raw response has a longer calendar, but this experiment does not broaden its analysis window.
- Current source classes are different: ERA5 reanalysis, SILO interpolated/model-derived fields, observation-derived satellite/gauge records, model-current/forecast, synthetic runtimes, and metadata-only candidates.
- Four requested points, model returned coordinates and external station evidence locations must remain separate. API returned altitude is not a verified site survey or native ERA5 orography.

## Idea points

- Attach a thin evidence catalogue and layer registry to the existing map. Make failed identifiability and data admission visible alongside useful descriptive results.
- Link the shared cursor to the current query without letting cursor position silently redefine the sample.
- Preserve complementary nonmatches and sparse/empty groups so a narrative cannot hide contradictory directions.

## Decisions

- Execute only #216 exploration/interface work; P2-B, C1 and PR187 remain frozen. Preserve P1's zero contour increment.
- One executable existing-data layer; 37 linked research/evidence assets; no copied unknown-rights candidate values in the view.
- Fixed condition and five demonstration queries; no exhaustive mining, optimization, significance or causal/forecast claim.
- Independent Draft from main; no source collector/workflow changes, merge, deployment or paid execution.

## Risks

- Shared ERA5 forcing, seasonal evolution, autocorrelation and place/elevation confounding can produce misleading relations. Aggregate signs can differ from grouped signs.
- The high-elevation30-day subset has n=1; it cannot support generalization.
- A Site's active metadata does not prove a successful live render. Its recorded automation is disabled; the actual current data writer is not established here.
- Rights, freshness, units and station support can drift. Fixed refs preserve what was used, not perpetual approval.

## Open questions

- Which elevation definition should the environmental question use? Native grid or surveyed site altitude is unknown here.
- Which source-independent, colocated observations can support the canonical four-site question under suitable rights and QC?
- Which existing process currently writes the daily branch, and which single deployment/update path should later be maintained?
- What event and held-out design would distinguish seasonal/shared-driver associations from added explanatory value?

## Next actions

1. Independent review of this Draft's calculations, map compatibility, index and evidence boundaries.
2. Founder chooses whether to authorize the proposed existing-site integration or additional read-only continuity audit.
3. Scientific protocol/data admission only under a separate release; do not reopen C1/P2-B by implication.

## Related project keywords

ClimateOS; EcoEngine; CCZPS; EcoChain; CarbonOS; ESG++; Field; State; ModelPort; Typed Earth Relations; four-site water map; environmental relationship exploration; scientific validation; ERA5; SILO; hydrology; vegetation; land history; soil; snow; ENSO; HEAT; provenance; human review.
