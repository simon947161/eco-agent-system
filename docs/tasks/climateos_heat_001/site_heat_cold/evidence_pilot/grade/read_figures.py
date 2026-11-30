"""Read factual coordinates from Vhile (2025), public PDF, printed pp. 33–34.

Run with a local copy of the original PDF. Prints the JSON transcribed in this
directory. No paper, image, or external data request is made by this script.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median

from pypdf import PdfReader


def trace_y(image, x, y_limits, colour):
    """Centre of visible line at x. Allow up to three pixels for occlusion."""
    for distance in range(4):
        heights = []
        for col in sorted({x - distance, x + distance}):
            for y in range(*y_limits):
                r, g, b = image.getpixel((col, y))
                if colour == "orange":
                    match = r > 225 and 65 < g < 185 and b < 75
                elif colour == "red":
                    match = r > 180 and g < 100 and b < 100
                else:
                    match = b > 180 and r < 100 and g < 100
                if match:
                    heights.append(y)
        if heights:
            return median(heights)
    return None  # Occluded traces cannot supply a point estimate.


def read_figures(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "3623788fd8f531ea73f00b07b536ffe93dae40f4dfe11293f4077e192b989df2"
    ):
        raise ValueError("Vhile PDF differs from the audited edition")
    pdf = PdfReader(path)
    temp = pdf.pages[45].images["/Im26"].image.convert("RGB")
    heat = pdf.pages[46].images["/Im27"].image.convert("RGB")
    if temp.size != (1190, 590) or heat.size != (1184, 590):
        raise ValueError("Unexpected embedded figure dimensions")
    # Figure 6.7: Jan 17 = x78, Feb 3 = x1099. Use full-day envelopes,
    # excluding the boundary pixels. T2 is visible over T1 for much of the plot.
    days_t2 = {}
    for day in (19, 21, 25, 29):
        begin = round(78 + (day - 17) * (1099 - 78) / 17)
        end = round(78 + (day - 16) * (1099 - 78) / 17)
        ys = []
        for x in range(begin + 1, end):
            for y in range(23, 515):
                r, g, b = temp.getpixel((x, y))
                if r > 225 and 65 < g < 185 and b < 75:
                    ys.append(y)
        days_t2[f"2025-01-{day}"] = [max(ys), min(ys)]
    # Figure 6.8: Jan 18 = x124, Feb 1 = x1124, one daily vertex.
    days = []
    for i in range(15):
        x = round(124 + i * 1000 / 14)
        days.append([trace_y(heat, x, (26 if x < 940 else 140, 510), colour)
                     for colour in ("red", "blue")])
    return {"fig_6_7_T2_daily_y_px_low_high": days_t2,
            "fig_6_8_daily_y_px_red_blue": days}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    values = read_figures(args.pdf)
    if args.check:
        saved = Path(__file__).with_name("vhile_points.json")
        if values != json.loads(saved.read_bytes()):
            raise SystemExit("Published figure coordinates differ")
        print("PASS: Vhile source PDF and readout")
    else:
        print(json.dumps(values, indent=2))
