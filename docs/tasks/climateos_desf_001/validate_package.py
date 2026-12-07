"""Validate this P0 research artifact, not its environmental hypotheses."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
EXCLUDED = {"evidence/manifest.json", "evidence/package_validation.json"}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2)+"\n"

def run(write=False):
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    entries = {}
    for p in files:
        name = p.relative_to(ROOT).as_posix()
        if name in EXCLUDED:
            continue
        data = p.read_bytes()
        data.decode("utf-8")
        entries[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    json_count = 0
    for name in entries:
        if name.endswith(".json"):
            read_json(name)
            json_count += 1
    local_targets = []
    pinned_links = set()
    for p in sorted(ROOT.glob("*.md")):
        content = p.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", content):
            if re.match(r"https?://", target):
                match = re.match(r"https://github.com/simon947161/eco-agent-system/(?:blob|tree)/([0-9a-f]+)/([^#]+)", target)
                if match:
                    require(len(match[1]) == 40, "unpinned Git reference: "+target)
                    pinned_links.add((match[1], match[2].rstrip("/")))
                continue
            if target.startswith("#"):
                continue
            destination = (p.parent / unquote(target.split("#")[0])).resolve()
            require(destination.is_relative_to(ROOT), "local target escapes package: "+target)
            generated_here = write and destination.relative_to(ROOT).as_posix() in EXCLUDED
            require(destination.exists() or generated_here, "broken local link: "+target)
            local_targets.append((p.name, target))
    sources = read_json("sources.json")["entries"]
    require([s["id"] for s in sources] == [f"S{i:02d}" for i in range(1, 27)], "source IDs")
    for source in sources:
        for key in ["title", "url", "read_status", "rights", "finding", "spatial_temporal_units_quality", "access_cost_and_limit"]:
            require(bool(source.get(key)), "missing source field: "+source["id"]+":"+key)
    snapshot = read_json("evidence/repository_snapshot.json")
    live = read_json("evidence/live_audit.json")
    reuse = read_json("evidence/reuse_audit.json")
    contract = read_json("state_flux_contract.json")
    arithmetic = read_json("evidence/heat_arithmetic.json")
    link_evidence = read_json("evidence/dependency_links.json")
    checked_links = {(r["ref"], r["path"]) for r in link_evidence["checks"] if r["status"] == "PASS"}
    require(pinned_links <= checked_links, "unverified fixed GitHub paths: "+str(pinned_links-checked_links))
    require(snapshot["base"] == "9eb7577e145e76161f9f1cd8509348b19c2904cc", "base changed")
    require(live["data_commit"] == snapshot["data"]["sha"], "data ref mismatch")
    require(live["actual_blob_sha"] == live["expected_blob_sha"] == snapshot["data"]["blob_sha"], "blob mismatch")
    require(not live["warnings"], "unresolved transfer warning")
    require(live["display_days"] == 84 and len(live["sites"]) == 4, "site/date count")
    require(len(live["negative_checks"]) == 3 and all(x["result"] == "REJECTED_AS_EXPECTED" for x in live["negative_checks"]), "negative controls")
    require(sum(len(s["view_input_comparisons"]) for s in live["sites"].values()) == 32, "array check count")
    for site in live["sites"].values():
        require(all(v == "PASS" for v in site["view_input_comparisons"].values()), "array failure")
        require(site["fields"]["temperature_2m_max"]["display_missing_dates"] == ["2026-11-30"], "missing-temperature statement")
    require(len(reuse["source_digest_checks"]) == 14 and all(c["status"] == "PASS" for c in reuse["source_digest_checks"]), "source digests")
    require(reuse["models_or_tests_executed_this_audit"] == 0 and reuse["science"] == "PENDING", "audit science boundary")
    require(reuse["pr155_current"] == contract["existing_base"], "architecture ref mismatch")
    require(contract["mci"]["coefficients"] is None and not contract["mci"]["computation_authorized"], "MCI gate")
    require(contract["status"] == "DESIGN_ONLY_NOT_EXECUTABLE_OR_ADMITTED", "contract status")
    require(arithmetic["physical_model_runs"] == 0 and all(v == "PASS" for v in arithmetic["checks"].values()), "arithmetic")
    manifest = {"scope": "P0_DELIVERY_BYTES", "excluded_self_referential_outputs": sorted(EXCLUDED), "files": entries}
    manifest_bytes = encode(manifest).encode("utf-8")
    report = {
        "status": "PASS", "scope": "DOCUMENT_AND_METADATA_CONSISTENCY_NOT_SCIENCE_VALIDATION",
        "manifest_files": len(entries), "json_inputs_parsed": json_count,
        "relative_file_links_checked": len(local_targets), "fixed_repository_paths_checked": len(pinned_links),
        "registered_sources": len(sources), "source_digest_checks": 14,
        "raw_to_view_arrays": 32, "negative_snapshot_cases": 3,
        "physical_model_runs": 0, "scientific_validation": "PENDING",
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest()
    }
    if write:
        (ROOT / "evidence/manifest.json").write_bytes(manifest_bytes)
        (ROOT / "evidence/package_validation.json").write_text(encode(report), encoding="utf-8")
    else:
        require((ROOT / "evidence/manifest.json").read_bytes() == manifest_bytes, "manifest differs from current files")
        require(read_json("evidence/package_validation.json") == report, "package validation receipt differs")
    print(json.dumps(report))
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Regenerate manifest after an intentional edit")
    args = parser.parse_args()
    run(args.write)
