"""Clock fixture used only for synthetic QA outside the execution workspace.

An expired R2 grant must never be reactivated by a test. Restrict this harness
to a disposable directory, a fixed fixture-only graph and no media executor.
"""
import json
from pathlib import Path
import sys
from unittest.mock import patch

import engine as e
import limits


def replay(command):
    here=Path.cwd()
    if here==e.ROOT or not (here/".disposable-fixture").is_file():
        raise PermissionError("QA only")
    rows=json.loads((here/"jobs.json").read_bytes())
    if any(r["executor"]!="fixture" for r in rows):
        raise PermissionError("fixture only")
    # Only wall-clock expiry is virtualized. Monotonic timeouts and the seal stay real.
    with patch("time.time",return_value=limits.START+1):
        return e.main(command)


if __name__=="__main__":
    sys.exit(replay(sys.argv[1]))
