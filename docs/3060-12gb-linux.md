# Building and running Basalt on one RTX 3060 12 GB (Linux)

The Linux counterpart of [3060-12gb-windows.md](3060-12gb-windows.md). Validated with CUDA 13.5
(pip wheels, no root), gcc 16, CMake 4.5, a Xeon E5-2673 v3 (AVX2, no AVX-512) and 62 GB of RAM.
The engine, the configs and the run commands are the same as on Windows; only the toolkit and the
toolchain differ.

## 1. Prerequisites

- An NVIDIA driver whose CUDA support is 13.x or newer (`nvidia-smi` shows it).
- CUDA Toolkit 13 with `nvcc`, `libcudart` and `libcublas`: either the distro package or the
  rootless pip wheels of section 2b. No root is needed for the wheels path.
- A C++20 compiler (g++ or clang++), CMake 3.24+, Ninja or make.
- Python 3.10+ for the server.
- 32 GB or more of RAM for Qwen4-35B-A3B Q4, the tested minimum of this fork.

## 2. Build

```sh
scripts/build-linux.sh                 # sm_86, qwen4exp only
scripts/build-linux.sh -m all          # every model
```

The script finds the toolkit (PATH, `CUDAToolkit_ROOT`, or the wheels location of 2b), adds the
symlinks a wheels toolkit misses, and runs:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CUDA_ARCHITECTURES=86 -DBASALT_MODELS=qwen4exp
cmake --build build -j "$(nproc)"
```

`-DCMAKE_CUDA_ARCHITECTURES=86` is the whole point: upstream defaults to `120` (Blackwell).
The result is `bin/basalt`, `bin/basalt-bench`, `bin/basalt-probe`, `bin/basalt-vision`.

### 2b. Rootless CUDA toolkit from pip wheels

```sh
python3 -m venv ~/.local/opt/cuda13
~/.local/opt/cuda13/bin/pip install nvidia-cuda-nvcc nvidia-cuda-runtime nvidia-cublas \
    nvidia-cuda-cccl nvidia-cuda-nvrtc ninja
```

The toolkit root is then
`~/.local/opt/cuda13/lib/python3.12/site-packages/nvidia/cu13` (the python version can differ).
Two notes:

- The PyPI packages named `nvidia-*-cu13` are deprecated stubs; the un-suffixed names above are
  the real ones.
- The wheels ship no unversioned library links (`libcudart.so` and friends) and keep the CCCL
  headers under `include/cccl/`. `build-linux.sh` adds the missing symlinks; pointing
  `CUDAToolkit_ROOT` at the directory by hand works the same way.

The driver must be new enough for the toolkit's CUDA version. CUDA 13.5 wheels need a driver with
CUDA 13.5 support; an older 13.x driver may refuse to run the binaries.

## 3. Python environment

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

`bin/basalt serve` picks `.venv/bin/python` up automatically when it exists, and falls back to
`python3` when it does not.

## 4. Model

The ready-made MTP pack (recommended, 33.65 GiB, already carries the MTP drafter):

```sh
mkdir -p models
curl -L -o models/Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt \
  "https://huggingface.co/ildargiv/Qwen4-35B-A3B-Basalt-sm86-3060-12gb/resolve/main/Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt"
```

The configs resolve `../models/...` relative to `configs/`, so the repo root's `models/` is where
they look. Converting from a GGUF instead: sections 4 and 5 of the Windows guide apply unchanged
with `.venv/bin/python` in place of `.venv\Scripts\python.exe`.

## 5. Config and run

`configs/one-3060-32gb-mtp.json` sets `spec` to 2, the measured sweet spot of the Windows
reference host; the Linux measurements below suggest 3 for a balanced mix and 8 for structured
output. Change the one number, then, from the repo root:

```sh
bin/basalt serve --config configs/one-3060-32gb-mtp.json
```

The server speaks the OpenAI and Anthropic APIs on `http://127.0.0.1:8080`, with a stats page at
`/`. It needs the VRAM the config plans for: nothing else may hold it (see Troubleshooting).

## 6. Benchmark

```sh
bin/basalt-bench --model models/Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt \
  -t conv,struct,prose -p 16384 --spec 3 --kv int8 --ram-reserve-mib 512 -o md
```

Run from the repo root; the fixtures are in `data/bench`.

## Linux measurements

RTX 3060 12 GB at its 170 W limit, Xeon E5-2673 v3 (AVX2), 62 GB RAM, Linux, CUDA 13.5 wheels,
pack `Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt`, `kv int8`, `--ram-reserve-mib 512`, `basalt-bench`
fixtures, n=1 per cell:

| spec | decode conv | decode struct | decode prose | prefill 16K |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 61 | 93 | 62 | 2639 |
| 3 | **64** | 93 | **63** | 2632 |
| 4 | 62 | 102 | 61 | 2528 |
| 8 | 60 | **117** | 62 | 2634 |

`kv k8v4` at spec 2 measured conv 63 and prose 59, inside the spread of `int8` and with a KV
quality tradeoff: keep `int8`.

Load: 21.7 GiB in 63 s, `cuda0` 9.4 GiB plus 12.3 GiB of RAM experts, kv int8 4.1 GiB, 64 slots.
The Windows reference host (32 GB RAM) measured spec 2 as its sweet spot; on this host spec 3 is
the balanced pick and spec 8 favours structured output while conv loses 1 tok/s. Single runs on
one host: observations, not guarantees.

## Troubleshooting

**`native head upload: out of memory (N MiB of M MiB VRAM free)`** at startup: another process
holds the VRAM (a desktop compositor, another inference server, a game). Check `nvidia-smi`,
free the card, and start the server again; the planner reserves what the config asks for and
refuses to share.

**`basalt: NVTX off, the CUDA toolkit has no nvtx3/nvToolsExt.h`**: the wheels toolkit carries no
NVTX headers. Harmless; the ranges are simply not emitted.

The RAM guard, the no-drafter decode collapse and the verify-window refusal are platform neutral:
see the Windows guide's Troubleshooting.