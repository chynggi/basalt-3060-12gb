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
| MTP pack | same base + MTP drafter, 33.65 GiB |
| KV | `int8` |

## MTP (spec 2) — recommended

```bat
bin\basalt-bench.exe ^
  --model C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt ^
  --gpu 0 -t conv,struct,prose -p 16384 ^
  --spec 2 --kv int8 --ram-reserve-mib 512 -o md
```

| Fixture | Tokens | tok/s | Accept % | Draft len |
| --- | ---: | ---: | ---: | ---: |
| conv | 1,053 | **56.1** | 75.6 | 1.06 |
| struct (greedy, JSON) | 7,230 | **83.6** | 87.6 | 1.65 |
| prose | 1,200 | **61.3** | 70.9 | 0.93 |
| pp16384 (engine / wall) | 16,676 | **2,183 / 2,005** | - | - |

## Spec sweep (MTP, same host, n=1)

| spec | conv | struct | prose | pp16384 |
| ---: | ---: | ---: | ---: | ---: |
| 0 (no drafter / baseline) | 43.9 | 51.9 | 51.5 | 2,165 |
| 1 | 48.5 | 53.7 | 51.8 | 2,197 |
| **2** | **56.1** | **83.6** | **61.3** | **2,183** |
| 3 | 54.2 | 84.7 | 61.0 | 2,184 |
| 4 | 32.3 | 79.2 | 57.6 | 2,186 |
| 8 | 57.3 | 79.2 | 59.0 | 2,176 |

Spec 2 is the sweet spot on this machine: best overall balance. Spec 4 over-drafts on
conversation (draft len 1.37, accept 72.3%) and loses to plain decode.

## Baseline (spec 0, no MTP)

```bat
bin\basalt-bench.exe --model <pack>.basalt --gpu 0 ^
  -t conv,struct,prose -p 16384 --spec 0 --kv int8 --ram-reserve-mib 512 -o md
```

| Fixture | Tokens | tok/s |
| --- | ---: | ---: |
| conv | 1,048 | **43.9** |
| struct | 7,230 | **51.9** |
| prose | 1,200 | **51.5** |
| pp4096 (engine / wall) | 4,191 | **1,177 / 1,093** |
| pp16384 (engine / wall) | 16,676 | **2,165 / 1,920** |

## Expert placement during decode

```
experts live in VRAM 7.4 GiB (39%), peer GPU 0.0 GiB (0%),
RAM 11.4 GiB (61%), file (SSD) 0.0 GiB (0%); 18.8 GiB in all
```

Nothing is streamed from the SSD while decoding; the CPU expert pool and the GPU split
the work. No AVX-512 on this Xeon (AVX2 only), which is the main CPU-side limit.

## Known limits

- 32K prefill aborts with `ERR RAM low (free < ram-reserve-mib)` on a 32 GB machine.
  16K is stable. Use `--ram-reserve-mib 512` or `--mmap-experts` for 32K.
- `--spec 8` with no drafter in the pack runs an empty verify window and drops to ~11.8 tok/s.
- Self-converted packs are slower than official `.basalt` packs (converter warning).
