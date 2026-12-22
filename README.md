# RTX PRO 6000 Blackwell rental: whole card or MIG slice? A cost-per-job calculator (December 2026)

**Short answer:** on December 22, 2026, one whole NVIDIA RTX PRO 6000 Blackwell (96 GB) rents from **$1.77 per GPU-hour** on the EverXCloud Marketplace (**$1.08** interruptible) and **$2.38** on EverXCloud Premium. A 48 GB MIG slice of the same card starts at **$0.77/h**, a 24 GB slice at **$0.45/h**. If your model and its KV cache fit in 24 or 48 GB, the slice is the cheaper job; if not, the whole card is.

This repository is a small, dependency-free tool to make that choice with your own numbers: memory you need, hours you expect to run, and whether your job can survive an interruption.

- `prices_2026-12-22.csv`: every RTX PRO 6000 price used below, with the time it was read
- `rtx_pro_6000_cost.py`: picks the lowest-cost configuration that fits your memory need and prints the cost of your job

Prices are read from the public feed https://everxcloud.ai/pricing.json?utm_source=github&utm_medium=parasite&utm_campaign=ps-rtx-pro-6000-location on 2026-12-22 at 08:44 UTC (whole-card Marketplace row updated; it read $1.29 at 00:03 UTC). Competitor prices were read on their public pricing pages the night before (Nebius re-read 22/12 08:55 UTC, unchanged). Prices move; rerun the script with fresh numbers before you budget a long job.

## Why this card is worth a look

| | RTX PRO 6000 Blackwell | H100 SXM |
|---|---|---|
| Memory | 96 GB GDDR7 | 80 GB HBM3 |
| Memory bandwidth | 1,792 GB/s | 3,350 GB/s |
| FP4 / FP8 | yes / yes | no / yes |
| NVLink | no (PCIe) | yes |
| Lowest on-demand price we read, 22/12/2026 | $1.77/h (EverXCloud Marketplace) | $4.24/h (EverXCloud Premium) |

More memory than an H100, about half the bandwidth, less than half the hourly price. That makes it a strong card for memory-bound single-GPU work (a quantized 70B model, a 32B model in FP8, diffusion and video models, fine-tuning with LoRA) and a weak one for multi-GPU training that needs NVLink.

## The prices, side by side (USD per GPU-hour, read 22/12/2026)

| Configuration | Memory | vCPU / RAM | On-demand from | Interruptible from |
|---|---|---|---|---|
| Whole card, Marketplace (Singapore) | 96 GB | 28 / 56 GB | $1.77 | $1.08 |
| Whole card, Premium (location on request) | 96 GB | provider-defined | $2.38 | n/a |
| MIG 2g.48gb slice, Marketplace | 48 GB | 14 / 28 GB | $0.77 (up to $1.06) | $0.47 |
| MIG 1g.24gb slice, Marketplace | 24 GB | 7 / 14 GB | $0.45 (up to $0.62) | $0.27 |

Two products, two prices, never merged: **Marketplace** is capacity listed by independent hosts and sold through EverXCloud; **Premium** is capacity from established data-center providers, for teams that want a named provider class and a location on request.

For reference, the public on-demand prices we read the same night for this card elsewhere: Nebius $1.80/h, CoreWeave $43.36 for an 8-GPU node ($5.42 per GPU), RunPod $0.69/h for a 24 GB MIG slice.

A MIG slice is a hardware partition of the GPU: its own memory, its own compute units, its own fault isolation. It is not time-sharing: a neighbor cannot slow your memory or crash your process.

## How to choose, in three questions

1. **How many GB do you need at peak?** Weights + KV cache + activations + framework overhead. A rule that rarely fails: weights in bytes times 1.2, plus the KV cache for your longest batch.
2. **How many hours?** A 2-hour experiment and a 300-hour fine-tune do not deserve the same answer: a few cents per hour is noise on the first and real money on the second.
3. **Can the job restart from a checkpoint?** If yes, interruptible capacity cuts the bill by roughly 40 %. If an interruption costs you a day of work, pay on-demand.

## Run it

```bash
python3 rtx_pro_6000_cost.py --gb 40 --hours 120
python3 rtx_pro_6000_cost.py --gb 80 --hours 300 --interruptible
```

Example output for a 40 GB need over 120 hours:

```
Need 40 GB for 120 h, on-demand
  MIG 1g.24gb slice   24 GB  does not fit
  MIG 2g.48gb slice   48 GB  $0.77/h  -> $   92.40
  Whole card (Mkt)    96 GB  $1.77/h  -> $  212.40
  Whole card (Prem)   96 GB  $2.38/h  -> $  285.60
Lowest cost that fits: MIG 2g.48gb slice, $92.40
```

The same job on a whole card costs $120.00 more for memory you never use. That gap is the whole point of renting a slice.

## Worked examples (on-demand prices of 22/12/2026)

| Job | Peak memory | Best fit | Hours | Cost |
|---|---|---|---|---|
| Serve Qwen 2.5 7B in BF16, short contexts | ~20 GB | 1g.24gb slice | 720 (one month) | $324.00 |
| Serve a 32B model in FP8 with 16k context | ~42 GB | 2g.48gb slice | 720 | $554.40 |
| LoRA fine-tune of a 32B model in 4-bit | ~45 GB | 2g.48gb slice | 40 | $30.80 |
| Llama 3.3 70B in FP8 (70 GB weights) + KV cache | ~85 GB | whole card | 100 | $177.00 |
| SDXL / Flux image generation batch | ~24-30 GB | 2g.48gb slice | 10 | $7.70 |

Memory figures are estimates for planning, not measurements: measure your own peak with `nvidia-smi --query-gpu=memory.used --format=csv -l 1` during a short test run, then rerun the calculator.

When the 70B row tempts you to go cheaper: 4-bit weights (~40 GB) would fit the 48 GB slice, but leave almost no room for the KV cache, so throughput drops as soon as several requests share the card. For production serving, the whole card is the honest answer.

## Check the machine before a long job

Before you start something that runs for days, spend two minutes confirming you got what you paid for:

```bash
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
nvidia-smi -L            # on a MIG slice you will see the MIG device and its profile
python3 -c "import torch; print(torch.cuda.get_device_name(0), round(torch.cuda.get_device_properties(0).total_memory/1e9,1),'GB')"
```

On a slice, `memory.total` shows the slice memory (about 24 or 48 GB), not 96 GB. That is expected.

## Get started

The prices above are on the RTX PRO 6000 page: [RTX PRO 6000 on EverXCloud](https://everxcloud.ai/en/gpu/rtx-pro-6000-96gb?utm_source=github&utm_medium=parasite&utm_campaign=ps-rtx-pro-6000-location). New customers get $5 of free GPU credit after a card check (nothing is charged), enough for about 11 hours on a 24 GB slice or close to 4 hours on a whole card at the Marketplace price.

## Data and licence

`prices_2026-12-22.csv` is released under CC BY 4.0. The code is MIT. Each row carries its source and the UTC time it was read. Corrections welcome through issues.

— Zachary Astruc, EverXCloud
