#!/usr/bin/env python3
"""Lowest-cost RTX PRO 6000 Blackwell configuration for a job. Prices: everxcloud.ai/pricing.json, 2026-12-22 08:44 UTC."""
import argparse

CONFIGS = [  # name, GB, on-demand from, interruptible from (None = not offered)
    ("MIG 1g.24gb slice", 24, 0.45, 0.27),
    ("MIG 2g.48gb slice", 48, 0.77, 0.47),
    ("Whole card (Mkt)", 96, 1.77, 1.08),
    ("Whole card (Prem)", 96, 2.38, None),
]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gb", type=float, required=True, help="peak GPU memory the job needs")
    p.add_argument("--hours", type=float, required=True, help="expected run time")
    p.add_argument("--interruptible", action="store_true", help="job restarts from checkpoints")
    a = p.parse_args()
    mode = "interruptible" if a.interruptible else "on-demand"
    print(f"Need {a.gb:g} GB for {a.hours:g} h, {mode}")
    best = None
    for name, gb, od, intr in CONFIGS:
        price = intr if a.interruptible else od
        if gb < a.gb:
            print(f"  {name:<19} {gb:>2} GB  does not fit")
            continue
        if price is None:
            print(f"  {name:<19} {gb:>2} GB  no {mode} offer")
            continue
        cost = price * a.hours
        print(f"  {name:<19} {gb:>2} GB  ${price:.2f}/h  -> ${cost:>8.2f}")
        if best is None or cost < best[1]:
            best = (name, cost)
    print(f"Lowest cost that fits: {best[0]}, ${best[1]:.2f}" if best else "Nothing fits on one card: split the model or pick a larger GPU.")

if __name__ == "__main__":
    main()
