# One RTX 3060 vs two RTX 3060s — what the second card actually buys

Both hosts run the same engine family (`sm_86` Basalt, Qwen4-35B-A3B, MTP drafter available). The
comparison is **not** a controlled experiment: different quant, different OS, different CPU, different
RAM, different prompt fixtures. Treat it as a bracket, not a verdict.

| | **This fork — 1 card** | **Reference — 2 cards** |
| --- | --- | --- |
| GPU | RTX 3060 12 GB (`sm_86`), 170 W | 2× RTX 3060 12 GB (`sm_86`), 24 GiB total |
| CPU | Xeon E5-2673 v3, 12C/24T, **AVX2** | i9-10920X, **AVX-512 + VNNI** |
| RAM | 32 GB DDR4 | 125 GiB |
| OS / runtime | Windows 10, native MSVC build | Ubuntu + Docker, CUDA 13.0.3 |
| Quant | `UD-Q4_K_M` → 33.37 GiB | `UD-Q4_K_XL` → 34.35 GiB |
| Where the experts live | 39% VRAM / 61% page-locked RAM / 0% SSD | ~11 GiB VRAM per card + 20.3 GiB PLE in RAM |

## Decode

| Configuration | 1 card | 2 cards | 2 cards vs 1 card |
| --- | ---: | ---: | ---: |
| No speculation (`spec 0` / `SPEC=OFF`), short prompt | 51.5 tok/s (prose) · 51.9 (struct) · 43.9 (conv) | **59.3 tok/s** | **+15%** (prose vs prose) |
| MTP, `spec 2` / `DRAFT=3` | 56.1 (conv) · 83.6 (struct) · 61.3 (prose) | **73.1 tok/s** (short, tuned: 71.9) | **+30%** (conv vs short) |
| MTP, 16K context | 56.1 (conv) | 69.5 tok/s (Q8 tuned) · 57.9 (Q4, untuned) | +0…+24% depending on tuning |

**Reading this honestly:** doubling the VRAM does not double decode. The second card adds roughly
15% without speculation and 25–30% with MTP. Structured output is the exception — on one card with
`spec 2` it already reaches 83.6 tok/s, above the two-card short-prompt figure, because the drafter
acceptance rate on JSON is higher than on prose.

## Prefill

| Context | 1 card (engine / wall) | 2 cards (Q4) | Delta |
| --- | ---: | ---: | ---: |
| 16K | 2,183 / 2,005 tok/s | 2,603.6 tok/s | **+19%** |
| 64K | not measured (32 GB RAM limit) | 3,988 tok/s | — |
| 128K | not measured | 4,320 tok/s | — |
| 256K | not measured | 4,214 tok/s | — |

Two cards buy long context more than they buy speed: 24 GiB of VRAM plus 125 GiB of RAM is what makes
128K–256K prefill possible at all. On 32 GB of RAM this fork is capped around 16K in practice.

## Why the gap is so small

In this engine, a token costs an expert dispatch across a pool that is **partly on the CPU**. With
12 GB of VRAM, ~61% of the experts sit in page-locked RAM, so decode waits on DDR4 bandwidth and on
the CPU kernels — not on the GPU's SM count. Adding a second card moves more experts into VRAM, which
helps, but it does not remove the serial dispatch chain that dominates the critical path.

That is also why `spec 2` (MTP) is the cheapest upgrade here: it cuts the number of dispatch rounds
per token instead of making each round faster.

## What this means if you are deciding

- **You already have one 3060 12 GB and 32 GB RAM** → the fork is the upgrade. MTP gives you more
  than a second card does, for free.
- **You need 128K+ context** → the second card is not optional; it is the only way to hold the KV
  cache and the expert pool at that length on this hardware.
- **You are choosing between a second GPU and a better CPU/RAM** → for decode, the CPU/RAM side is
  the binding constraint in this fork. AVX-512 VNNI is a real factor (the reference host has it, this
  one does not), and so is DDR4 bandwidth.
- **You want maximum tokens per second per dollar** → one card + MTP + `--ram-reserve-mib` tuned to
  keep zero SSD reads beats two cards on cost by a wide margin.

## Reproducing

One card (this repo):

```bat
bin\basalt-bench.exe --model <model.basalt> --gpu 0 ^
  -t conv,struct,prose -p 16384 --spec 2 --kv int8 --ram-reserve-mib 512 -o md
```

Two cards (reference host): see [`README-3060X2.md`](README-3060X2.md) and
[`QWEN4-35B-A3B.md`](QWEN4-35B-A3B.md) §4–5 for the Docker configuration, `PLE_IO=ram`, and the
8K→256K cold-prefill sweep.

Both sets are `n=1` per fixture. The two-card numbers come from the upstream port's author, not from
this repo; they are reproduced here as published, with the methodology differences left visible.
