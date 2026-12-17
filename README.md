# Basalt 3060 12GB — chynggi’s personal fork

This is my unofficial, independently maintained fork of [ildargiv/basalt-3060-12gb](https://github.com/ildargiv/basalt-3060-12gb).
I use it to test changes to Qwen4 inference on the RTX 3060 12 GB, including DFlash2 decoding,
SM86 kernels and tokenizer caching. In commits that adapt external work, `Original-Author` credits
the authors of the source changes.

## Upstream project and benchmarks

The badges, prebuilt releases and benchmark results below come from Ildar Gaisin’s upstream project.
Performance may differ when you build this fork.

[![ci](https://github.com/ildargiv/basalt-3060-12gb/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ildargiv/basalt-3060-12gb/actions/workflows/ci.yml)
[![release](https://img.shields.io/github/v/release/ildargiv/basalt-3060-12gb)](https://github.com/ildargiv/basalt-3060-12gb/releases)
[![model](https://img.shields.io/badge/Hugging%20Face-model%20pack-yellow)](https://huggingface.co/ildargiv/Qwen4-35B-A3B-Basalt-sm86-3060-12gb)

The upstream project is a turnkey, MIT-licensed fork of the [Basalt](https://github.com/jesdga95/basalt)
inference engine for **one NVIDIA RTX 3060 12 GB** (Ampere, `sm_86`) with **32 GB of RAM** on Windows.
With the MTP drafter (spec 2) it runs **Qwen4-35B-A3B Q4_K_M** at **56.1 tok/s** (conversation),
**83.6 tok/s** (structured) and **61.3 tok/s** (prose) decode, with **0% of experts read from the SSD**.
Baseline without MTP: 43.9 / 51.9 / 51.5 tok/s.

<img src="assets/rtx3060-12gb.jpg" alt="ASUS GeForce RTX 3060 12 GB test bench" width="520">

*Test bench: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Xeon E5-2673 v3, 32 GB DDR4, Windows 10.*

- **Engine:** Basalt 0.6.2, self-built with MSVC 19.44 and CUDA 13.0.48 for `sm_86`.
- **Model:** `Qwen4-35B-A3B` `UD-Q4_K_M` → `.basalt`. Base pack: 33.37 GiB, 12 sections; MTP pack: 33.65 GiB, 15 sections.
- **Lineage:** `jesdga95/basalt` → [`giocom/basalt-3060X2`](https://github.com/giocom/basalt-3060X2)
  (branch `sm86-rtx3060`, commit `6b354c3`) → [ildargiv/basalt-3060-12gb](https://github.com/ildargiv/basalt-3060-12gb) → `chynggi/basalt-3060-12gb`.
- **License:** MIT (engine), Apache-2.0 (Qwen4 weights, not distributed).
- **Model pack (HF):** <https://huggingface.co/ildargiv/Qwen4-35B-A3B-Basalt-sm86-3060-12gb>
- **Site:** <https://ildargiv.github.io/basalt-3060-12gb/> · **AI agents:** [`llms.txt`](llms.txt)
- **Upstream measurements dated:** 2026-12-06 · **Measurements:** engine timings, `--spec 0` and `--spec 2` (MTP), `kv int8`, n=1.

> **Not the official build.** The `sm_86` port is `giocom`'s work; `ildargiv` added a native Windows
> build, one-card configs, a Qwen4 converter, and measured numbers for a single card. Self-built
> binaries and packs are slower than official `.basalt` releases, and the converter says so.

---

## Upstream benchmark results

Hardware: RTX 3060 12 GB (`sm_86`, 170 W limit), Intel Xeon E5-2673 v3 (12C/24T, AVX2, **no
AVX-512**), 32 GB DDR4, Windows 10 19045, driver 616.92 (CUDA 13.4 runtime).

### MTP (spec 2) — recommended

```bat
bin\basalt-bench.exe --model models\Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt --gpu 0 ^
  -t conv,struct,prose -p 16384 --spec 2 --kv int8 --ram-reserve-mib 512 -o md
```

| Test | tok/s | Note |
| --- | ---: | --- |
| decode `conv` | **56.1** | 1,053 generated, 75.6% accept, draft 1.06 |
| decode `struct` | **83.6** | 7,230 generated, 87.6% accept, draft 1.65 |
| decode `prose` | **61.3** | 1,200 generated, 70.9% accept, draft 0.93 |
| prefill 16,384 | **2,183** engine / 2,005 wall | 16,676 prompt tokens |

### Baseline (spec 0, no MTP)

| Test | tok/s | Note |
| --- | ---: | --- |
| decode `conv` | **43.9** | 1,048 generated |
| decode `struct` | **51.9** | 7,230 generated |
| decode `prose` | **51.5** | 1,200 generated |
| prefill 4,096 | **1,177** engine / 1,093 wall | 4,191 prompt tokens |
| prefill 16,384 | **2,165** engine / 1,920 wall | 16,676 prompt tokens |

Expert placement during decode:

```
experts live in VRAM 7.4 GiB (39%), peer GPU 0.0 GiB (0%),
RAM 11.4 GiB (61%), file (SSD) 0.0 GiB (0%); 18.8 GiB in all
```

Raw data: [`BENCHMARKS.md`](BENCHMARKS.md) and the
[flight log](https://github.com/ildargiv/rtx3060-strata-tuning).

**Honest calibration.** These are n=1 observations per fixture, not n=4 conclusions. One run was
taken while a 1.6 GB download was active and is tagged `under-traffic` in the flight log. The
reference fork's machine (2× RTX 3060, 125 GB RAM, AVX-512) reports 59.3 tok/s without MTP; this is
a different host, engine and model, so the two are not one series.

## Requirements

- Windows 10/11 x64 (Linux works with the original fork's CMake commands).
- NVIDIA driver with CUDA 13 support (tested: 616.92).
- **CUDA 13 runtime DLLs** `cublas64_13.dll` and `cublasLt64_13.dll`, plus the VC++ 2015–2022 x64
  runtime. Install the CUDA 13 Toolkit or place both DLLs next to the exe.
- **32 GB RAM** is the tested minimum for Qwen4-35B-A3B Q4 in upstream tests.

## Quick start (Windows)

Clone the repository to `C:\Basalt`. The shipped configs resolve the pack relative to the config
folder (`..\models\...`), so the converter below writes exactly where they look. Clone it elsewhere
and the `-Out` path, the configs, and the benchmark `-Model` path have to change together.

```powershell
# 1. Build (finds vcvars64/CMake/Ninja itself)
powershell -ExecutionPolicy Bypass -File scripts\build-windows.ps1

# 2. Convert a Qwen4 GGUF (creates .venv and installs requirements)
powershell -ExecutionPolicy Bypass -File scripts\convert-qwen4.ps1 `
  -Gguf "C:\path\Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf" `
  -Out  "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt"

# 3. Serve the OpenAI/Anthropic-compatible API on 127.0.0.1:8080
bin\basalt.exe serve --config configs\one-3060-32gb.json

# 4. Benchmark
powershell -ExecutionPolicy Bypass -File scripts\bench.ps1 `
  -Model "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt"
```

Upstream prebuilt binaries: [release v0.6.2-sm86-win64-r2](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
(the portable zip there has the engine, `serve/`, `configs/` and `scripts/` together).

## Known limits

- **32K prefill can trip the engine RAM guard on 32 GB.** 16K is stable. Lower `--ram-reserve-mib`
  (512 or 256) or use `--mmap-experts`; expect the OS to page.
- **No AVX-512 on Xeon E5 v3.** The CPU expert pool runs on AVX2 and is the main reason this is
  slower than the 2×3060 reference with a Cascade Lake.
- **`--spec 8` without a drafter costs ~3.7×**: 11.77 tok/s instead of ~44. Use `--spec 0` for a
  baseline, and `--spec 2/4/8` only with an MTP pack.
- **The base pack ships without the MTP drafter.** The ready-made MTP pack is on
  [Hugging Face](https://huggingface.co/ildargiv/Qwen4-35B-A3B-Basalt-sm86-3060-12gb); to build it
  yourself, fetch the 31 `mtp.*` tensors (1.6 GB) with `tools/convert/mtp_fetch.py` and re-convert
  with `--mtp-source`.

## Features inherited from ildargiv

| File | Purpose |
| --- | --- |
| `scripts/build-windows.ps1` | Native MSVC build for `sm_86` + `qwen4exp`. |
| `scripts/build-linux.sh` | Native Linux build for `sm_86` + `qwen4exp`, finds a system toolkit or rootless CUDA pip wheels. |
| `scripts/convert-qwen4.ps1` | Venv + GGUF → `.basalt`, with optional `--mtp-source`. |
| `scripts/bench.ps1` | `basalt-bench` with settings that are correct on 32 GB. |
| `configs/one-3060-32gb.json` | One GPU, 32K context, int8 KV, `spec 0`. |
| `configs/one-3060-32gb-mtp.json` | Same, for the MTP pack, `spec 2` (sweet spot). |
| `docs/3060-12gb-windows.md` | Full build, convert, run and troubleshooting guide. |
| `docs/3060-12gb-linux.md` | Linux build and run guide, with measured Linux spec numbers. |
| `BENCHMARKS.md` | Numbers, command and caveats. |
| `FORK-NOTES.md` | Exact lineage and every change against `giocom`'s branch. |
| `site/` + `translations/` | SEO/GEO site and 24 translated landing pages. |

## Who this is for

- **One Ampere card with 12 GB** (RTX 3060 12 GB, 3060 Ti, 3070) and **32 GB+ RAM**.
- You want a **35B MoE** model locally on Windows, not just 7B–14B.
- You care that it works and does not spill to the SSD more than about a specific runtime.

**Probably not for you** if you have less than 32 GB RAM, need the llama.cpp/ollama ecosystem for
arbitrary models, or expect official-release performance from a self-built pack.

## Community bench matrix

Real machines, real numbers — one row per GPU/RAM/spec combination:
[`bench-reports/`](bench-reports/README.md). Add yours with the
[Bench report form](https://github.com/ildargiv/basalt-3060-12gb/issues/new?template=bench-report.yml)
— the results live in the pinned [Bench matrix #1](https://github.com/ildargiv/basalt-3060-12gb/issues/1).
Quick posts also work in [Discussions → Bench results](https://github.com/ildargiv/basalt-3060-12gb/discussions/categories/bench-results);
setups and "why doesn't mine start" go to
[Discussions → Show your setup](https://github.com/ildargiv/basalt-3060-12gb/discussions/categories/show-your-setup).

## FAQ

**Does a 35B model fit on 12 GB?** Not in VRAM alone. The upstream configuration keeps 39% of the experts in VRAM and
61% in page-locked RAM, and reads nothing from the SSD during decode.

**Why not 59.3 tok/s like the 2×3060 reference?** That number is a different host (2 cards, 125 GB
RAM, AVX-512, no MTP). Here one card, a quarter of the RAM and AVX2 — decode is RAM/CPU-bound, not
VRAM-bound. With MTP this host reaches 56.1 / 83.6 / 61.3 tok/s; without MTP it is 43.9 / 51.9 / 51.5.
Full side-by-side: [`COMPARISON-1x-vs-2x-3060.md`](COMPARISON-1x-vs-2x-3060.md).

**Is MTP measured?** Yes — on this host, spec 2 gives 56.1 tok/s (conv), 83.6 tok/s (struct) and
61.3 tok/s (prose). The full spec sweep is in [`BENCHMARKS.md`](BENCHMARKS.md); the base pack ships
without the drafter, the MTP pack is on Hugging Face.

## Translations

English is canonical. Landing pages in the languages with 80M+ speakers:
[简体中文](translations/zh-Hans/README.md) ·
[हिन्दी](translations/hi/README.md) ·
[Español](translations/es/README.md) ·
[العربية](translations/ar/README.md) ·
[Português](translations/pt/README.md) ·
[Русский](translations/ru/README.md) ·
[日本語](translations/ja/README.md) ·
[Français](translations/fr/README.md) ·
[Deutsch](translations/de/README.md) ·
[Bahasa Indonesia](translations/id/README.md) ·
[বাংলা](translations/bn/README.md) ·
[اردو](translations/ur/README.md) ·
[한국어](translations/ko/README.md) ·
[Türkçe](translations/tr/README.md) ·
[Tiếng Việt](translations/vi/README.md) ·
[मराठी](translations/mr/README.md) ·
[తెలుగు](translations/te/README.md) ·
[Kiswahili](translations/sw/README.md) ·
[Hausa](translations/ha/README.md) ·
[ਪੰਜਾਬੀ](translations/pa/README.md) ·
[Tagalog](translations/tl/README.md) ·
[தமிழ்](translations/ta/README.md) ·
[فارسی](translations/fa/README.md) ·
[Naijá](translations/pcm/README.md)

## Lineage and license

- Upstream engine: [`jesdga95/basalt`](https://github.com/jesdga95/basalt) — MIT, Blackwell `sm_120`.
- `sm_86` port: [`giocom/basalt-3060X2`](https://github.com/giocom/basalt-3060X2), branch
  `sm86-rtx3060` — MIT.
- This fork: MIT, same copyright notices (`LICENSE`, `THIRD_PARTY_LICENSES`).
- Qwen4 weights are **not** included; they are Apache-2.0, as their model card and `LICENSE` say.

## Support the upstream project

If this saved you a day of build/convert/debug, a star on [the upstream repository](https://github.com/ildargiv/basalt-3060-12gb) helps other 12 GB owners find it. The most
useful contribution is a bench report from a different GPU — see [`bench-reports/`](bench-reports/README.md).

## Cite the upstream benchmarks

```bibtex
@misc{gaisin2026basalt3060,
  title  = {Basalt 3060 12GB: Qwen4-35B-A3B on one RTX 3060 12GB},
  author = {Gaisin, Ildar},
  year   = {2026},
  url    = {https://github.com/ildargiv/basalt-3060-12gb},
  note   = {MIT-licensed Basalt fork; engine timings from basalt-bench}
}
```
