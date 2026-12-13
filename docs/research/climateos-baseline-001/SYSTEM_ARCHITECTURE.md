# ClimateOS Research Baseline — system architecture v0.1

This is a supplier-independent data/decision architecture assembled from existing project work, not a claim that every component is deployed. Reuse Issues #210/#216/#219/#223 and existing Eco Engine/DESF/Box research.

```mermaid
flowchart LR
  A[Public climate / satellite / GNSS products] --> B[Source adapters with licence + version] 
  C[Field devices: purchased / partner / custom] --> D[Open device interface + edge capture]
  D --> E[Immutable raw observations + QC + clock + local buffer]
  B --> F[Data admission + unit/time/geometry normalization]
  E --> F
  F --> G[ClimateOS Fields / provenance / uncertainty]
  G --> H[DESF dynamic ecological state fields]
  G --> I[Relationship Explorer / verified statistics]
  H --> J[Eco Engine: physical and ecological accounting]
  I --> J
  J --> K[Scenario comparison / counterfactual limits]
  K --> L[ClimateOS Box decision support]
  L --> M[Human review, scope and action authorization]
  G --> N[Four-square map with manifest version/freshness]
```

## Shared contract
Every value carries source/product/release, license/attribution, variable/unit, geometry, observed/valid/issue/retrieved times, representation (`observation|reanalysis|forecast|interpolated|derived|synthetic`), QC, missingness, uncertainty, raw hash and processing version. No consumer infers freshness from mtime. Activation is atomic; failure leaves a last-good snapshot and visible stale reason.

## Software/hardware separation
Device acquisition and raw storage are portable; edge compute converts/protects data and buffers offline; Eco Engine handles transparent scientific transforms; DESF encodes state/uncertainty; possibility-computing is a design direction for exploring bounded alternatives, not a validated physical engine; ClimateOS Box presents evidence and human-approved options. Third-party vendor cloud is optional and never the sole raw-data source.

## Deployment status
The four-site map is a static embedded snapshot. Existing scheduled workflow retains artifacts but does not activate/publish; main Pages pipeline does not target it. Therefore dynamic ingestion/publish/read path is **BLOCKED**, not completed.
