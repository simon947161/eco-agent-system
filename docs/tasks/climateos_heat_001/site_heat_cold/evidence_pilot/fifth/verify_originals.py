"""Check the locally obtained public originals; no downloads or service access."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path

from pypdf import PdfReader

from replay import ROOT, load_rows


def open_original(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Different edition: {path.name}")
    return PdfReader(path)


def check_roros(reader):
    # Original Figure 6.12, not the later flow or demand at a cleaning station.
    fig = reader.pages[48].images["/Im31"].image.convert("RGB")
    blue = (0, 104, 201)
    groups = [list(xs) for is_bar, xs in itertools.groupby(
        range(fig.width), key=lambda x: fig.getpixel((x, 265)) == blue
    ) if is_bar]
    if fig.size != (847, 308) or len(groups) != 16:
        raise ValueError("Unexpected monthly plot")
    # The horizontal baseline is y=267. Avoid white labels inside each bar.
    heights = []
    for group in groups:
        x = group[0] + 3
        heights.append(267 - min(y for y in range(267) if fig.getpixel((x, y)) == blue))
    data = json.loads((ROOT / "evidence.json").read_bytes())["roros_fig_6_12"]
    printed = data["first_quarter_2024"] + data["first_quarter_2025"]
    # Scale from the tall May 2024 bar with printed label 476. Resolution ~2 units/pixel.
    for index, label in zip([0, 1, 2, 12, 13, 14], printed, strict=True):
        if abs(476 * heights[index] / heights[4] - label) > 2:
            raise ValueError(f"Monthly bar height disagrees with label {label}")
    if reader.attachments:
        raise ValueError("Vhile attachment inventory changed")


def check_brewery(cec, doe):
    # The CEC does not distribute Table 4 as PDF text. Check the fixed edition
    # and its table image, then verify selected numeric columns against DOE's
    # text table. Both publications report the same tests.
    if cec.pages[28].images["/Im0"].image.size != (1191, 328):
        raise ValueError("Unexpected California Table 4 image")
    if any(key.lower().endswith((".csv", ".xlsx")) for key in cec.attachments):
        raise ValueError("Published data attachment inventory changed")
    matches = [line.split() for line in doe.pages[12].extract_text().splitlines()
               if re.fullmatch(r"\d+(?:\.\d+)?(?:\s+\d+(?:\.\d+)?){9}", line.strip())]
    rows = load_rows()
    if len(matches) != len(rows):
        raise ValueError("Different number of published operating points")
    keys = ("hot_us_gpm", "hot_in_C", "hot_out_C", "cold_us_gpm",
            "cold_in_C", "cold_out_C", "reported_kW")
    for row, match in zip(rows, matches, strict=True):
        if [float(row[k]) for k in keys] != [float(match[i]) for i in (0, 1, 2, 4, 5, 6, 8)]:
            raise ValueError(f"Published operating point differs: {row['point']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("vhile", "cec", "doe"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    vhile_pdf = open_original(args.vhile, "3623788fd8f531ea73f00b07b536ffe93dae40f4dfe11293f4077e192b989df2")
    cec_pdf = open_original(args.cec, "918201e68db99162573c02909544779c25e56839e69071baa76ea05e2b1d9ae8")
    doe_pdf = open_original(args.doe, "ad7f65dd0aaf54a19f0891e961387842f98726c33e4ace9252e64e085e07324b")
    check_roros(vhile_pdf)
    check_brewery(cec_pdf, doe_pdf)
    print("PASS: 3 original SHA-256s, 6 monthly bars, 35 paired numeric cells")
