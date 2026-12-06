# Building and running Basalt on one RTX 3060 12 GB (Windows)

This is the long version of the quick start. It was written on Windows 10 with CUDA 13.0,
MSVC 19.44 and a single RTX 3060 12 GB. The same source builds on Linux with the original
fork's commands.

## 1. Prerequisites

- NVIDIA driver with CUDA 13 support.
- CUDA Toolkit 13.0 (the build uses `nvcc` from it).
- Visual Studio 2022 Build Tools (MSVC x64) — the full IDE is not needed.
- CMake 3.24+ and Ninja. Both ship inside Build Tools:
  `C:\BuildTools\Common7\IDE\CommonExtensions\Microsoft\CMake\...`
- Python 3.10+ for the converter and the server.
- Enough RAM for the experts that do not fit in VRAM. 32 GB is the tested minimum for
  Qwen4-35B-A3B Q4 with this fork.

## 2. Build

From the repo root, in an **x64 Native Tools** prompt, or with `vcvars64.bat` sourced:

```bat
call "C:\BuildTools\VC\Auxiliary\Build\vcvars64.bat"

cmake -S . -B build -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DCMAKE_CUDA_ARCHITECTURES=86 ^
  -DBASALT_MODELS=qwen4exp ^
  -DCMAKE_MAKE_PROGRAM="C:\BuildTools\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe"

cmake --build build -j 12
```

`-DCMAKE_CUDA_ARCHITECTURES=86` is the whole point: upstream defaults to `120` (Blackwell).
`-DBASALT_MODELS=qwen4exp` builds only the Qwen4-Exp model to keep the build short; use
`all` if you want every model.

The result is `bin\basalt.exe`, `bin\basalt-bench.exe`, `bin\basalt-probe.exe`,
`bin\basalt-vision.exe`.

`basalt.exe` links against the CUDA runtime DLLs `cublas64_13.dll` and `cublasLt64_13.dll`.
They are installed by the CUDA 13 Toolkit. If you copy the binaries to another machine,
either install the CUDA 13 runtime there or put those two DLLs next to the exe.

The script `scripts\build-windows.ps1` does exactly this and finds the tools for you.

## 3. Python environment

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -U pip
.venv\Scripts\pip.exe install -r requirements.txt
```

`scripts\convert-qwen4.ps1` creates this venv if it is missing. It tries `py -3.12`, then
`-3.11`/`-3.10`, then `python`: any Python 3.10+ works, and `requirements.txt` pins numpy per
version.

## 4. Convert the GGUF

These commands assume the repository is at `C:\Basalt` (the quick start says the same). The
configs resolve `..\models\...` relative to `configs\`, so `C:\Basalt\models` is where they look.

```bat
.venv\Scripts\python.exe tools\convert\convert.py ^
  --gguf "C:\path\Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf" ^
  --no-vision --no-draft --compat-bf16 ^
  --out "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt" ^
  --force --workers 8
```

- `--no-vision` skips the `mmproj` projector (add `--mmproj` if you want images).
- `--no-draft` leaves the GGUF's next-n block out; the drafter is supplied separately.
- `--compat-bf16` converts non-BF16 dense tensors to BF16, which the engine reads natively.

The converter prints a warning that a self-converted pack is slower than an official
`.basalt`. That is expected.

## 5. Optional: MTP (speculative decoding)

The Qwen4 GGUF has no usable MTP head; the official checkpoint does. Fetch the 31 `mtp.*`
tensors (about 1.6 GB) with HTTP Range requests:

```bat
.venv\Scripts\python.exe tools\convert\mtp_fetch.py fetch --out C:\Basalt\mtp --revision main
```

`tools/convert/mtp_fetch.py` in this fork points at `Qwen/Qwen4-35B-A3B`. The upstream
script points at `Qwen/Qwen3.8-Flash-Next`; change `REPO` if you are on the original.

Then re-convert with the drafter:

```bat
.venv\Scripts\python.exe tools\convert\convert.py ^
  --gguf "C:\path\Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf" ^
  --no-vision --no-draft --mtp-source C:\Basalt\mtp --compat-bf16 ^
  --out "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M-MTP.basalt" ^
  --force --workers 8
```

Run with `--spec 2` (the measured sweet spot on this host); spec 4 over-drafts on conversation,
and the engine default is 8.

## 6. Config

`configs\one-3060-32gb.json`:

```json
{
  "version": 2,
  "models": [{
    "model": "../models/Qwen4-35B-A3B-UD-Q4_K_M.basalt",
    "gpu": "0",
    "max-context": 32768,
    "kv": "int8"
  }],
  "engine": {
    "vram-reserve-mib": 700,
    "ram-reserve-mib": 512,
    "expert-cache": "auto",
    "prefill": 8192,
    "spec": 0
  },
  "server": { "host": "127.0.0.1", "port": 8080 }
}
```

Model paths are relative to the config file. Use `one-3060-32gb-mtp.json` for the MTP pack
(that one sets `spec` to 2, the measured sweet spot).

## 7. Run

```bat
bin\basalt.exe serve --config configs\one-3060-32gb.json
```

The server speaks the OpenAI and Anthropic APIs on `http://127.0.0.1:8080`.

## 8. Benchmark

```bat
powershell -ExecutionPolicy Bypass -File scripts\bench.ps1 ^
  -Model "C:\Basalt\models\Qwen4-35B-A3B-UD-Q4_K_M.basalt"
```

## Troubleshooting

**`ERR RAM low (free < ram-reserve-mib)`** — the engine's RAM guard tripped, usually on a
long prefill. Lower `--ram-reserve-mib` (512 or 256), or add `--mmap-experts` so the expert
copy is evictable instead of page-locked. On 32 GB, 16K prefill is safe; 32K is borderline.

**Decode is ~11 tok/s instead of ~44** — you are running `--spec 8` with a pack that has no
drafter. Use `--spec 0` (or build the MTP pack).

**`unknown argument: generate`** — the engine mode is `basalt --model ... --tokens ...`;
`generate` is not a subcommand.

**`runs its experts in verify windows: it needs --spec T`** — pass `--spec 8 --prefill 8192`
for a one-shot generate, or `--spec 0` in serve mode.

**No AVX-512** — expected on Xeon E5 v3. The CPU expert pool falls back to AVX2 and is
slower than the reference Cascade Lake. Nothing to fix.
