# Benchmarks — 1× RTX 3060 12 GB, 32 GB RAM, Windows

All numbers below are from the engine's own timers (`basalt-bench`), not from a wrapper.

## Setup

| | |
| --- | --- |
| GPU | NVIDIA GeForce RTX 3060 12 GB, `sm_86`, power limit 170 W |
| CPU | Intel Xeon E5-2673 v3, 12 cores / 24 threads, AVX2 (no AVX-512) |
| RAM | 32 GB DDR4 |
| OS | Windows 10, driver 616.92, CUDA runtime 13.4 |
| Toolchain | CUDA 13.0.48, MSVC 19.44, CMake/Ninja |
| Engine | Basalt 0.6.2, fork `giocom/basalt-3060X2` @ `6b354c3` (branch `sm86-rtx3060`) |
| Model | `unsloth/Qwen4-35B-A3B-GGUF` `UD-Q4_K_M` → `.basalt` 33.37 GiB |
| Pack | self-converted, no vision, no MTP |
| KV | `int8` |

## Command

```bat
bin\basalt-bench.exe ^
  --model C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt ^
  --gpu 0 ^
  -t conv,struct,prose ^
  -p 16384 ^
  --spec 0 --kv int8 --ram-reserve-mib 512 ^
  -o md --logs C:\Basalt\benchlogs
```

`--spec 0` is deliberate: without a drafter in the pack, `--spec 8` runs an empty verify
window and costs ~4× decode speed.

## Decode

| Fixture | Tokens generated | tok/s |
| --- | ---: | ---: |
| conv (temperature 0.6) | 1001–1176 | **43.8–43.9** |
| struct (greedy, JSON) | 7230–7630 | **50.5–51.9** |
| prose (temperature 0.6) | 1200 | **51.5** |

## Prefill

| Depth | Prompt tokens | Engine tok/s | Wall tok/s |
| ---: | ---: | ---: | ---: |
| 4096 | 4191 | **1177** | **1093** |
| 16384 | 16676 | **2165** | **1920** |

## Expert placement during decode

```
experts live in VRAM 7.4 GiB (39%), peer GPU 0.0 GiB (0%),
RAM 11.4 GiB (61%), file (SSD) 0.0 GiB (0%); 18.8 GiB in all
```

Nothing is streamed from the SSD while decoding; the CPU expert pool and the GPU split
the work. This is why decode stays in the 40–50 tok/s range on one card.

## Reference point

The `giocom/basalt-3060X2` reference (2× RTX 3060, 125 GB RAM, Linux/Docker, Cascade Lake
with AVX-512) reports:

| Config | tok/s |
| --- | ---: |
| Q4, `SPEC=OFF` | 59.3 |
| Q4 + MTP | 73.1 |
| Q8 + MTP | 51.8 |

This machine has half the cards, a quarter of the RAM and no AVX-512, so 44–52 tok/s is a
reasonable single-card result. MTP should add roughly the same relative gain here
(pending; the `mtp.*` tensors are fetched from `Qwen/Qwen4-35B-A3B`).

## Known limit

A 32K prefill aborts with `ERR RAM low (free < ram-reserve-mib)` on a 32 GB machine.
16K is stable. If you need 32K, use `--ram-reserve-mib 512` or `--mmap-experts`, and expect
the OS to page.
