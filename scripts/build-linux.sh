#!/bin/sh
# Build basalt for one RTX 3060 12 GB: sm_86, qwen4exp by default.
# The Linux twin of build-windows.ps1. Finds the CUDA toolkit, configures and builds.
#
# Usage: scripts/build-linux.sh [-b BUILDDIR] [-m MODELS] [-j JOBS] [-c CUDA_ROOT]
#   -b  build directory (default: build)
#   -m  BASALT_MODELS value (default: qwen4exp; "all" builds every model)
#   -j  parallel jobs (default: nproc)
#   -c  CUDA toolkit root (default: found automatically)
#
# Automatic toolkit search, in order:
#   1. $CUDAToolkit_ROOT, if set
#   2. nvcc on PATH (its parent's parent is the toolkit root)
#   3. a rootless pip-wheels toolkit under ~/.local/opt/cuda*/lib/python3*/site-packages/nvidia/cu13
#
# A wheels toolkit ships without unversioned library links and without top-level thrust/cub
# headers; this script adds the missing symlinks (idempotent), then builds.
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"

build_dir=build
models=qwen4exp
jobs=$(nproc 2>/dev/null || echo 8)
cuda_root=${CUDAToolkit_ROOT:-}

while getopts "b:m:j:c:h" opt; do
  case $opt in
    b) build_dir=$OPTARG ;;
    m) models=$OPTARG ;;
    j) jobs=$OPTARG ;;
    c) cuda_root=$OPTARG ;;
    h) sed -n '2,17p' "$0"; exit 0 ;;
    *) sed -n '2,17p' "$0"; exit 1 ;;
  esac
done

# ---- find the toolkit ----
if [ -z "$cuda_root" ] && command -v nvcc >/dev/null 2>&1; then
  cuda_root=$(CDPATH= cd -- "$(dirname -- "$(command -v nvcc)")/.." && pwd)
fi
if [ -z "$cuda_root" ]; then
  for d in "$HOME"/.local/opt/cuda*/lib/python3*/site-packages/nvidia/cu13; do
    if [ -x "$d/bin/nvcc" ]; then cuda_root=$d; break; fi
  done
fi
if [ -z "$cuda_root" ] || [ ! -x "$cuda_root/bin/nvcc" ]; then
  echo "error: no CUDA toolkit found (no nvcc on PATH, none under ~/.local/opt/cuda*)." >&2
  echo "Install CUDA 13 (distro package) or the rootless wheels toolkit:" >&2
  echo "  python3 -m venv ~/.local/opt/cuda13" >&2
  echo "  ~/.local/opt/cuda13/bin/pip install nvidia-cuda-nvcc nvidia-cuda-runtime \\" >&2
  echo "      nvidia-cublas nvidia-cuda-cccl nvidia-cuda-nvrtc ninja" >&2
  echo "See docs/3060-12gb-linux.md." >&2
  exit 1
fi

# ---- wheels layout: add the links CMake and the sources expect ----
if [ -d "$cuda_root/cccl" ]; then
  for lib in cudart cublas cublasLt nvrtc nvvm; do
    if [ ! -e "$cuda_root/lib/lib$lib.so" ]; then
      v=$(ls "$cuda_root/lib/" 2>/dev/null | grep -E "^lib$lib\\.so\\.[0-9]+$" | head -1 || true)
      [ -n "$v" ] && ln -s "$v" "$cuda_root/lib/lib$lib.so"
    fi
  done
  for h in thrust cub; do
    [ -e "$cuda_root/include/$h" ] || ln -s "cccl/$h" "$cuda_root/include/$h"
  done
fi

# ---- find the generator ----
gen=""
ninja=$(command -v ninja 2>/dev/null || true)
if [ -z "$ninja" ]; then
  for n in "$HOME"/.local/opt/cuda*/bin/ninja; do
    [ -x "$n" ] && ninja=$n && break
  done
fi
if [ -n "$ninja" ]; then gen=Ninja; fi

echo "root   : $root"
echo "toolkit: $cuda_root ($("$cuda_root/bin/nvcc" --version | tail -1 | sed 's/^.*: //'))"
echo "gen    : ${gen:-Unix Makefiles}"
echo "arch   : sm_86, models: $models, jobs: $jobs"

# ---- configure and build ----
if [ -n "$gen" ]; then
  cmake -S . -B "$build_dir" -G "$gen" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CUDA_ARCHITECTURES=86 \
    -DBASALT_MODELS="$models" \
    -DCUDAToolkit_ROOT="$cuda_root" \
    -DCMAKE_CUDA_COMPILER="$cuda_root/bin/nvcc" \
    -DCMAKE_MAKE_PROGRAM="$ninja"
else
  cmake -S . -B "$build_dir" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CUDA_ARCHITECTURES=86 \
    -DBASALT_MODELS="$models" \
    -DCUDAToolkit_ROOT="$cuda_root" \
    -DCMAKE_CUDA_COMPILER="$cuda_root/bin/nvcc"
fi
cmake --build "$build_dir" -j "$jobs"

echo ""
echo "Built: $root/bin"
ls -lh "$root/bin" | tail -n +2 | awk '{printf "  %-18s %s\n", $NF, $5}'
echo ""
echo "Next: .venv with requirements.txt, the model pack in models/, then"
echo "  bin/basalt serve --config configs/one-3060-32gb-mtp.json   (from the repo root)"