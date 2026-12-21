# Existing map extension and one evidence catalogue

The executable deliverable is an extension of the PR203 four-site map, not a new application, database, API, scheduler or platform. `build.py` checks the upstream map blob and a fixed existing daily snapshot, injects `panel.html` / `panel.css` / `engine.js` / `panel.js`, and emits `prototype.html`. The original map file, viewer, production collectors and workflows remain untouched. The generated HTML is a disposable compiled view, not a second canonical data store.

The original cards, coordinate map, `data` object, `state.day`, `setDay`, shared metric scales and chart rendering continue to run. The new panel reads that same `data` and follows the same date cursor through a DOM observer. A query uses the full fixed window; the cursor annotates the selected day and never silently changes denominators. Upstream live fetching is disabled only in the derived offline artifact, with `connect-src 'none'` as a second boundary. Historical ENSO numbers are replaced by an explicit historical-source link in the derivative because this execution did not revalidate them; upstream bytes remain intact.

```mermaid
flowchart LR
  A[Canonical fixed daily Git blob] --> B[Hash and raw to view checks]
  M[Existing four-site map] --> V[Compiled offline view]
  B --> V
  C[Linked evidence catalogue] --> L[Layer registry]
  L --> Q[One bounded descriptive query]
  V --> Q
  Q --> R[Counts dates units missingness provenance]
  Q --> G[Validation gate stays blocked]
```

## Reuse of Field / State / ModelPort and typed graph

The fixed [PR155 graph contract](https://github.com/simon947161/eco-agent-system/blob/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/docs/tasks/climateos_adaptive_earth_relations_runtime_001/GRAPH_SCHEMA.md) and [Field/State source](https://github.com/simon947161/eco-agent-system/blob/a2863dbf3543f7e74f6b6a6a4725cb99f6fefe30/cczps_lite/integration/earth_system_coupling/state.py) establish the integration boundary. This PR reuses their source/version, hash, units, time, spatial support, QC, uncertainty, lineage and evidence-class semantics in a read-only viewer adapter. It does **not** claim to have run those physical ports or add a second solver.

| Existing contract | This increment | Future gate |
|---|---|---|
| `Field.source_id/source_version/input_sha256/license/qc/uncertainty/lineage` | Layer catalogue and immutable Git ref; `source_inputs.json` carries file digests; embedded receipt carries raw-response digests; unknown uncertainty remains unknown | Product-level rights and support before numerical admission |
| `TimeSupport` and `Grid` | UTC date labels, exact calendar joins, requested vs returned coordinates, declared layer depth | Actual interval bounds, native grid geometry and explicit spatial transform before runtime ingestion |
| `State` checkpoint/immutable observations | Query reads fixed arrays without mutation; no writeback or state advance | Versioned snapshot swap and rollback proposed separately |
| `ModelPort.required_fields/step` | No invocation. A daily maximum °C temperature is not instantaneous K `ta`; daily mean soil is not instantaneous `water` | A separately reviewed adapter must define and test conversion and temporal semantics; never relabel to pass a gate |
| `STATISTICAL_ASSOCIATION` / `HYPOTHESIS_CANDIDATE` | Results are descriptive context only | Numeric forcing remains false; no causal promotion |
| `DIAGNOSTIC_DERIVATION` | Existing daily soil storage = volumetric model content × 1000 mm | This arithmetic does not establish root-zone sensor truth |
| Shared upstream and atomic exchange | One source object; no duplicate fetch or physical feedback execution | Existing coupled ledger and rollback must be reused if ever separately approved |

The graph currently supports identity conversion and a bounded field catalogue, not arbitrary observation loading. Vendoring its entire unmerged runtime into main would obscure that boundary. This PR therefore links the fixed runtime and provides explicit mapping requirements, while implementing only the authorized map/exploration increment.

## Schema and eligibility

`evidence_catalog.json` is the maintained index, with 37 linked assets. `evidence.schema.json` defines required provenance, licence, units/depth, valid and available times, freshness, QC, uncertainty, lineage, availability and two separate eligibility flags. `layer_registry.json` references that catalogue, enumerates four canonical locations, and admits exactly one layer to this prototype. `layer_registry.schema.json` describes that narrow versioned contract.

`available_bytes` means bytes exist in the named canonical repository artifact; it is not an automatic right to copy, an assertion that every byte was inspected, or scientific approval. `evidence_level` says what was actually read. `metadata-only`, `restricted` and `missing` remain distinct. Unknown rights expose links and metadata only. External stations never populate the four canonical location identities.

Observation, model, reanalysis, forecast, synthetic and metadata-only labels are distinct. Satellite retrievals and rated gauge flows may be observation-derived, while still carrying processing and support uncertainty. A successful engineering check cannot change `validation_eligible` from false.

## Bounds and compatibility

One query at a time; four response options, four lags, at most four sites and 366 input dates (current snapshot84); 20 UI attempts per opening. No pairwise correlation matrix, model fitting, adaptive search, API calls or account credentials. There is no cross-opening global query budget: reopening resets the local counter, so exported exploratory attempts must be retained and counted in any future scientific study. Defaults are transparent demonstration choices, not a preregistered causal study.

Numeric comparisons use the stored precision; independent arithmetic parity tolerance is `1e-9`. Condition tolerances are separate user inputs. Missing values are not zeros; no unit/depth/day conversion occurs silently. The layer gate rejects mixed support before matching. For future layers, the registry and adapters require a new review and tests, not merely adding a label.
