# GPU Bench Journals

Community-measured results for `basalt-3060-12gb`. The goal is simple: **one row per real machine** so a person with the same GPU can predict what they will get.

> These are community reports, not project claims. The canonical project numbers stay in [`../BENCHMARKS.md`](../BENCHMARKS.md).

## How to add your result

1. Run `basalt-bench` (same fixtures as the main benchmark if possible):
   ```bat
   bin\basalt-bench.exe --model <model.basalt> --gpu 0 ^
     -t conv,struct,prose -p 16384 --spec 2 --kv int8 --ram-reserve-mib 512 -o md
   ```
2. Open a **[Bench report issue](https://github.com/ildargiv/basalt-3060-12gb/issues/new?template=bench-report.yml)**
   — it is a form, no markdown required. Paste the raw output.
3. Your numbers get added to the table in
   **[Bench matrix #1](https://github.com/ildargiv/basalt-3060-12gb/issues/1)**, which is pinned.
   A PR with a row is also welcome, but the issue form is enough.

## GPU journals (Discussions)

Per-GPU threads for raw runs, notes and quirks:

- [RTX 3060 12 GB (sm_86)](https://github.com/ildargiv/basalt-3060-12gb/discussions/4)
- [RTX 3060 Ti 8 GB (sm_86)](https://github.com/ildargiv/basalt-3060-12gb/discussions/5)
- [RTX 3070 8 GB (sm_86)](https://github.com/ildargiv/basalt-3060-12gb/discussions/6)
- [RTX 4060 Ti 16 GB (sm_89 / Ada)](https://github.com/ildargiv/basalt-3060-12gb/discussions/7)
- [Other Ampere / 12 GB+ cards](https://github.com/ildargiv/basalt-3060-12gb/discussions/8)

## Row template

```md
| 2026-MM-DD | GPU (VRAM) | CPU | RAM | OS | Driver/CUDA | Model/quant | spec | conv | struct | prose | prefill 16k (eng/wall) | Notes |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2026-12-04 | RTX 3060 12GB | Xeon E5-2673 v3 | 32 GB DDR4 | Win10 19045 | 616.92 / 13.4 | Qwen4-35B-A3B UD-Q4_K_M | 2 | 56.1 | 83.6 | 61.3 | 2183 / 2005 | n=1, no SSD spill |
```

## Reports

| Date | GPU (VRAM) | CPU | RAM | OS | Driver/CUDA | Model/quant | spec | conv | struct | prose | prefill 16k (eng/wall) | Notes |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2026-12-04 | RTX 3060 12GB (sm_86) | Xeon E5-2673 v3 (12C/24T, AVX2) | 32 GB DDR4 | Win10 19045 | 616.92 / CUDA 13.4 | Qwen4-35B-A3B UD-Q4_K_M | 0 | 43.9 | 51.9 | 51.5 | 2165 / 1920 | reference, n=1, 0% SSD spill |
| 2026-12-04 | RTX 3060 12GB (sm_86) | Xeon E5-2673 v3 (12C/24T, AVX2) | 32 GB DDR4 | Win10 19045 | 616.92 / CUDA 13.4 | Qwen4-35B-A3B UD-Q4_K_M (MTP) | 2 | 56.1 | 83.6 | 61.3 | 2183 / 2005 | reference, n=1, 75-88% accept |
| 2026-12-05 | RTX 3060 12GB (sm_86) | AMD Ryzen 5 5600 | 32 GB | Win10 | CUDA 13.5 | Qwen4-35B-A3B UD-Q4_K_M (MTP) | 2 | 69.0 | 100.0 | 68.0 | 2336 / n/a | community, n=1, [issue #10](https://github.com/ildargiv/basalt-3060-12gb/issues/10), 66.7-87.1% accept |

## What to include (so numbers are comparable)

- GPU model + VRAM + power limit (if non-stock).
- CPU (AVX2/AVX-512 matters for the CPU expert pool) and RAM size/speed.
- OS, NVIDIA driver, CUDA runtime.
- Exact model/quant and whether the pack includes MTP.
- `--spec`, `--kv`, context/prefill length, `--ram-reserve-mib`.
- Whether there was SSD spill, RAM-guard trip, thermal throttle, or background load.
- n=1/n=3/n=5. Single runs are OK if labeled.

## Notes on comparability

- Decode is sensitive to CPU/RAM bandwidth in this fork (experts live partly in RAM). Same GPU + different CPU/RAM = different tok/s.
- `struct` benefits most from MTP; compare like-with-like (`spec 0` vs `spec 0`, `spec 2` vs `spec 2`).
- Prefill numbers depend on prompt length and cache state; keep `-p 16384` when possible.
