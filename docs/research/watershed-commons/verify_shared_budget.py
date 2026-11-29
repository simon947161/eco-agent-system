"""Probe the per-job reservation boundary of the pinned #193 discovery agent.

Run with the evidence_pilot directory as the only argument. Both upstream
transports are replaced with local functions. All rates and limits are fixtures.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import gmtime, strftime
from unittest.mock import patch


def main():
    agent_dir = Path(sys.argv[1]).resolve() / "agent"
    sys.path.insert(0, str(agent_dir))
    import discover

    template = json.loads((agent_dir / "example_job.json").read_bytes())
    with TemporaryDirectory() as tmp:
        state = Path(tmp)
        offline = discover.encode(discover.run(template, False, state))
        if offline != (agent_dir / "offline_receipt.json").read_bytes():
            raise ValueError("Offline receipt differs from the pinned reference")

        job = dict(template, max_model_calls=1,
                   rates_verified_today_utc=strftime("%Y-%m-%d", gmtime()),
                   input_rate_micro_usd_per_million=450000,
                   output_rate_micro_usd_per_million=1800000)
        proposed_shared_limit = discover.reserve(job)
        job["budget_micro_usd"] = proposed_shared_limit

        def run_one(job_id):
            return discover.run(dict(job, job_id=job_id), True, state)

        with (patch.dict(os.environ, {"OPENAI_API_KEY": "fixture", "OPENAI_PROJECT_ID": "fixture"}),
              patch.object(discover, "read_json", side_effect=AssertionError("Unexpected network request")),
              patch.object(discover, "candidates", return_value=[]),
              patch.object(discover, "select_live", return_value={"action": "stop", "index": 0}) as model):
            with ThreadPoolExecutor(max_workers=2) as executor:
                receipts = list(executor.map(run_one, ("fixture-a", "fixture-b")))
            run_one("fixture-a")
            if model.call_count != 2:
                raise ValueError("Unexpected number of simulated model calls")
        reserved = [receipt["reserved_micro_usd"] for receipt in receipts]
        if reserved != [proposed_shared_limit] * 2:
            raise ValueError("Reservation behaviour changed; re-evaluate the finding")
        print(json.dumps({
            "mode": "local_mocks_only",
            "offline_receipt_sha256": hashlib.sha256(offline).hexdigest(),
            "proposed_shared_limit_micro_usd": proposed_shared_limit,
            "reserved_per_job_micro_usd": reserved,
            "total_reserved_micro_usd": sum(reserved),
            "simulated_model_calls_after_duplicate": model.call_count,
            "real_model_calls": 0,
        }, indent=2))


if __name__ == "__main__":
    main()
