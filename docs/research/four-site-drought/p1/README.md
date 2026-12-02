# Four-site P1 · public drought diagnostic evidence

[中文 Founder 审阅](FOUNDER_ZH.md) · [来源、许可及变量矩阵](SOURCES_ZH.md) · [计算结果](results/diagnostics.json) · [执行回执](results/RECEIPT.md)

This directory extends the [frozen P0](https://github.com/simon947161/eco-agent-system/tree/86fc57dba0d6da357888932c2f7f2bbaa7ef6bb3/docs/research/four-site-drought). It uses its four coordinates, parser, frozen archive and cutoff. Its collection commands are manual research tools. Parent [#122](https://github.com/simon947161/eco-agent-system/issues/122), [P0 #203](https://github.com/simon947161/eco-agent-system/pull/203), shared evidence [#150](https://github.com/simon947161/eco-agent-system/issues/150).

### Offline replay

From this directory, with Python 3.12 and the packages in `requirements.txt`:

```sh
python -m pip install -r requirements.txt
python replay.py --output replay-output/diagnostics.json
python figures.py --results replay-output
python -m unittest discover -s . -p test_pilot.py -v
python -m unittest discover -s .. -p test_diagnose.py -v
```

The replay first verifies [all frozen inputs](inputs.sha256.json), including the original P0 archive. Compare the parsed JSON to [the checked-in result](results/diagnostics.json). Every measured value has a site, native source and time support. The momentary site snapshots and issued forecasts archived on DELL-DORA are a separate evidence family. This pilot does not need access to that host.

### Repeat acquisition in a fresh directory

```sh
python acquire_silo.py --out fresh
python acquire_silo.py --seasonal --out fresh
python acquire_silo.py --history --out fresh
python acquire_silo.py --one-day 2026-11-30 --out fresh
python vegetation.py --out fresh
python hydrology.py --out fresh
python gauge_links.py --out fresh
python context_data.py --part hourly --out fresh
python context_data.py --part snow --out fresh
python context_data.py --part static --out fresh
python context_data.py --part tile --out fresh
python land_history.py --out fresh
python raster_adapter.py fresh/202611.monthly_rain.tif fresh/tile.json
```

New retrievals can contain upstream revisions. Preserve them as separate vintages and compare hashes, units, metadata, dates and QC before promotion. The published subset includes packed SILO values and scale/fill attributes, full ERA5 responses, WaterML with native qualifiers, raw NOAA pixel integers with QA and source object identifiers, polygon and drainage queries, and an attributed original SILO raster. Binary inputs are gzip or GeoTIFF. The manifest pins the originals. Compressed bytes can vary across gzip implementations.

### Optional research TIFF intake

`raster_adapter.py LOCAL.tif METADATA.json` reads a local, single-band, georeferenced file and samples the original P0 points. Use [the open SILO example](sample/tile.json) for the required JSON structure. For any proposed third-party TIFF obtain the producer, upstream product IDs and version, variable/units, processing and QA, interval/timezone, map of categories or scaling, CRS/datum, affine grid and pixel convention, dimensions, band/nodata, release timestamp, checksum, authorisation to analyse, and separate permission to redistribute/retain. Record whether it is a point-in-time snapshot or a revised hindcast. A populated licence field is a metadata check; it cannot grant rights. Keep restricted files, credentials and parcel boundaries outside this repository. No FeedWatch data file is needed for any test.
