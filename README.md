# Basalt 3060 12GB — an sm_86 community fork

A turnkey fork of [Basalt](https://github.com/jesdga95/basalt) for **one NVIDIA RTX 3060
12 GB** (Ampere, `sm_86`) with **32 GB of system RAM**, on Windows or Linux.

The `sm_86` port itself comes from [`giocom/basalt-3060X2`](https://github.com/giocom/basalt-3060X2)
(branch `sm86-rtx3060`, commit `6b354c3`). That fork was validated on **2× RTX 3060 + 125 GB RAM**
under Linux/Docker. This fork adds what a *single* 12 GB card with 32 GB of RAM needs:

- a Windows-native MSVC build script (the original recipe is a Linux Dockerfile);
- configs for one card (`gpu: "0"`, `max-context` 32K, `kv int8`);
- a conversion script for `Qwen4-35B-A3B` GGUF → `.basalt`;
- measured numbers and the caveats that come with 32 GB of RAM.

## Measured results

Hardware: RTX 3060 12 GB (`sm_86`, 170 W), Xeon E5-2673 v3 (12C/24T, AVX2, **no AVX-512**),
32 GB DDR4, Windows 10, driver 616.92, CUDA 13.0.48, MSVC 19.44.

Model: `unsloth/Qwen4-35B-A3B-GGUF` `UD-Q4_K_M` → `.basalt` 33.37 GiB, `kv int8`, `--spec 0`.

| Test | tok/s |
| --- | ---: |
| decode conv (1200 tokens) | **43.8–43.9** |
| decode struct (8192 tokens) | **50.5–51.9** |
| decode prose (1200 tokens) | **51.5** |
| prefill 4096 (engine / wall) | **1177 / 1093** |
| prefill 16384 (engine / wall) | **2165 / 1920** |

The fork's reference machine (2× 3060, 125 GB RAM) reports 59.3 tok/s without MTP and
73.1 tok/s with MTP. One card with half the RAM lands at 44–52 tok/s, which is the point:
the model still fits, mostly in VRAM + RAM, with **0% of experts read from the SSD during decode**.

> **Use `--spec 0` for a baseline.** With `--spec 8` and no drafter in the pack the engine runs
> an empty verify window and drops to ~11.8 tok/s. Plain decode is ~44 tok/s.

## Memory placement

With the Q4_K_M pack the engine places the experts as follows:

- VRAM: 7.4 GiB (39%)
- RAM: 11.4 GiB (61%, page-locked)
- file (SSD): 0.0 GiB (0%)

## Quick start (Windows)

```powershell
# 1. Build (from an x64 VS 2022 / BuildTools prompt, or let the script find vcvars)
powershell -ExecutionPolicy Bypass -File scripts\build-windows.ps1

# 2. Convert the GGUF (needs Python 3.10+ and pip install -r requirements.txt)
powershell -ExecutionPolicy Bypass -File scripts\convert-qwen4.ps1 `
  -Gguf "C:\path\Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf" `
  -Out  "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt"

# 3. Serve
bin\basalt.exe serve --config configs\one-3060-32gb.json

# 4. Benchmark
powershell -ExecutionPolicy Bypass -File scripts\bench.ps1 `
  -Model "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt"
```

Linux is the same build as the original fork:

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CUDA_ARCHITECTURES=86 -DBASALT_MODELS=qwen4exp
cmake --build build -j
```

## Caveats on 32 GB of RAM

- 16K prefill works. **32K prefill can hit the engine's RAM guard** (`free < ram-reserve-mib`);
  lower it with `--ram-reserve-mib 512`, or use `--mmap-experts` to make the expert copy evictable.
- No AVX-512 on this Xeon: the CPU expert pool runs on AVX2 and is the main reason this is
  slower than the 2×3060 reference (which used a Cascade Lake with AVX-512).
- A self-converted pack is slower than an official `.basalt`; the converter says so itself.
- MTP (speculative decoding) needs the `mtp.*` tensors from `Qwen/Qwen4-35B-A3B`
  (`tools/convert/mtp_fetch.py`, 31 tensors, ~1.6 GB) and a re-convert with `--mtp-source`.

## Lineage and license

- Upstream engine: [`jesdga95/basalt`](https://github.com/jesdga95/basalt) — MIT.
- `sm_86` port: [`giocom/basalt-3060X2`](https://github.com/giocom/basalt-3060X2),
  branch `sm86-rtx3060` — MIT.
- This fork: MIT, same copyright notices, see `LICENSE` and `THIRD_PARTY_LICENSES`.
- Qwen4 weights are under the Qwen community license; this repo ships **no weights**.

## What is in this repo

- `configs/` — one-card configs (with and without MTP).
- `scripts/` — Windows build, GGUF conversion, benchmark.
- `docs/3060-12gb-windows.md` — the long version.
- `BENCHMARKS.md` — the numbers and how they were taken.
- `FORK-NOTES.md` — exact lineage and what changed.
