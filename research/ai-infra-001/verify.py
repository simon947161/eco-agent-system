"""Offline integrity and cross-reference checks. Optional PDF and original-byte checks."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def check(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", type=Path, help="Directory of unmodified HTTP bodies, named by source ID")
    args = parser.parse_args()
    matrix = read_csv("consent_matrix.csv")
    register = read_csv("source_register.csv")
    ids = {r["source_id"] for r in register}
    check(len(ids) == len(register), "Duplicate source ID")
    check(all(all(row.values()) for row in matrix + register), "Empty required field")
    expected = [f"{part}{n}" for part, count in [("A", 34), ("B", 79), ("C", 21)] for n in range(1, count + 1)]
    conditions = [r for r in matrix if r["record_type"] == "condition"]
    check([r["final_clause"] for r in conditions] == expected, "Incomplete or duplicate condition")
    expected_draft = {f"{part}{n}" for part, count in [("A",34),("B",76),("C",21)] for n in range(1,count+1)}
    check({r["draft_clause"] for r in conditions} == expected_draft | {"NONE"}, "Incomplete draft crosswalk")
    check([r["final_clause"] for r in conditions if r["draft_clause"] == "NONE"] == ["B26", "B48", "B49"], "Added conditions")
    check(len(matrix) == 194 and len({r["final_clause"] for r in matrix}) == 194, "Matrix record count")
    md = (ROOT / "consent_matrix.md").read_text(encoding="utf-8")
    for r in matrix:
        check(set(r["source_ids"].split()) <= ids, "Missing source")
        for field in ["obligation","evidence_to_check"]:
            check(r[field] in md, f"Missing {field} in Markdown for {r['final_clause']}")
        check(f"| {r['final_clause']} / {r['final_pdf_page']} | {r['draft_clause']} / {r['draft_pdf_page']} |" in md, "Markdown locator")
        check(r["verification_status"].endswith("IMPLEMENTATION_UNKNOWN"), "Unwarranted compliance claim")
    for r in register:
        check(re.fullmatch("[0-9a-f]{64}",r["sha256"]) is not None, "Fingerprint format")
        check(r["url"].startswith("https://") and r["hash_url"].startswith("https://"), "Source URL")
    manifest = json.loads((ROOT / "api_task.json").read_text(encoding="utf-8"))
    check(manifest["budget"]["authorized_spend"] == manifest["budget"]["authorized_paid_calls"] == 0, "Spend gate")
    check(manifest["human_approval"]["required"] and not manifest["execution"]["enabled"], "Approval gate")
    check(all((ROOT / name).is_file() for name in manifest["input_files"]), "Missing manifest input")
    print(f"PASS {len(conditions)} final conditions, {len(expected_draft)} draft conditions, {len(matrix)} matrix rows, {len(ids)} source records, Markdown concordance and API gates")
    if args.sources:
        aliases = {"M01S": "M01", "P09PDF": "P09pdf"}
        def path(key):
            return args.sources / aliases.get(key, key)
        for r in register:
            check(hashlib.sha256(path(r["source_id"]).read_bytes()).hexdigest() == r["sha256"], f"Source changed: {r['source_id']}")
        print(f"PASS original-byte SHA-256 for {len(register)} register records")
        from pypdf import PdfReader  # Optional, already bundled on the execution host.
        for key, clause_field, page_field, expected_ids in [("J02","final_clause","final_pdf_page",set(expected)),("J03","draft_clause","draft_pdf_page",expected_draft)]:
            pages = [p.extract_text(extraction_mode="layout") for p in PdfReader(path(key)).pages]
            found = {}
            for num, text in enumerate(pages, 1):
                for clause in re.findall(r"^\s*([ABC]\d+)\.\s", text, re.M):
                    found[clause] = num
            check(set(found) == expected_ids, f"PDF clause inventory {key}")
            for r in conditions:
                k = r[clause_field]
                if k != "NONE":
                    check(found[k] == int(r[page_field].split("-")[0]), f"Page mismatch {key}/{k}")
        paper = PdfReader(path("P09PDF"))
        table = " ".join(paper.pages[23].extract_text().split())
        check("Campus 1200 0.1 0.9" in table and "ISPT Julius Avenue 170 0.5 0.5" in table, "Scenario rows 59 and 62")
        check("F(QE) F(QH)" in " ".join(paper.pages[21].extract_text().split()), "Cooling column order")
        print("PASS both PDF inventories and clause start pages; preprint rows 59/62 and column order")

if __name__ == "__main__":
    main()
