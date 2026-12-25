#!/usr/bin/env python3
"""Seedance price calculator — AlphaDrama vs BytePlus vs fal.ai.

AlphaDrama price checked 2026-12-26; BytePlus and fal.ai checked 2026-12-07. See pricing.json for sources.
Usage:
  python3 calculator.py --seconds 30 --model seedance-2.5
  python3 calculator.py --seconds 60 --model seedance-2.5 --compare
"""
import argparse
import json
import math
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "pricing.json").read_text())

def cost(seconds: int, per_30s):
    if isinstance(per_30s, list):
        return (per_30s[0] * seconds / 30, per_30s[1] * seconds / 30)
    return (per_30s * seconds / 30, per_30s * seconds / 30)

def clip_cost(seconds: int, model):
    """AlphaDrama bills a fixed price per clip, not per second."""
    clips = math.ceil(seconds / model["alphadrama_max_clip_seconds"])
    lo, hi = model["alphadrama_usd_per_30s"]
    return clips * lo, clips * hi

def savings(price, lo, hi):
    a, b = price - hi, price - lo
    return f"${a:.2f} - ${b:.2f}" if a >= 0 else "none guaranteed at this length"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seconds", type=int, default=30)
    p.add_argument("--model", default="seedance-2.5")
    p.add_argument("--compare", action="store_true", default=True)
    args = p.parse_args()

    m = DATA["models"][args.model]
    lo, hi = clip_cost(args.seconds, m)
    b_lo, b_hi = cost(args.seconds, m["byteplus_usd_per_30s"])
    f_lo, f_hi = cost(args.seconds, m["fal_usd_per_30s"])

    print(f"{args.seconds}s {m['name']} (720p) — AlphaDrama checked {DATA['checked_date']}, others {DATA['competitor_checked_date']}")
    print(f"  AlphaDrama: ${lo:.2f} - ${hi:.2f}")
    print(f"  BytePlus:   ${b_lo:.2f}")
    print(f"  fal.ai:     ${f_lo:.2f}")
    print(f"  You save vs BytePlus: {savings(b_lo, lo, hi)}")
    print(f"  You save vs fal.ai: {savings(f_lo, lo, hi)}")
    print("  Source: https://www.getalphadrama.com/pricing")

if __name__ == "__main__":
    main()
