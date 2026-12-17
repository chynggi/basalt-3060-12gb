# Fork notes — exact lineage

This repository is a thin, practical fork. It does not re-implement the `sm_86` port; it
packages what one 12 GB card with 32 GB of RAM actually needs.

## Where the code comes from

```
jesdga95/basalt            (upstream, MIT, Blackwell sm_120)
        │
        └── giocom/basalt-3060X2   forked at sm86-rtx3060 @ 6b354c3, synced with main @ 35e4f25e7
                    │              (sm_86 port, validated on 2× 3060 + 125 GB, Linux/Docker)
                    │
                    └── this fork: basalt-3060-12gb
                                   (1× 3060 + 32 GB, native Windows MSVC, Qwen4-35B-A3B)
```

Engine version in the tree: **Basalt 0.7.2**.

The first commit was a snapshot without history. `giocom/main` was merged with 6b354c3 as the
merge base, so later syncs are a plain `git merge giocom/main` after
`git remote add giocom https://github.com/giocom/basalt-3060X2`.

## What this fork adds

| File | Purpose |
| --- | --- |
| `scripts/build-windows.ps1` | Finds vcvars64/CMake/Ninja and builds `sm_86` + `qwen4exp` with MSVC. |
| `scripts/convert-qwen4.ps1` | Creates the Python venv and converts a Qwen4 GGUF, with or without MTP. |
| `scripts/bench.ps1` | Runs `basalt-bench` with the settings that are correct on 32 GB. |
| `configs/one-3060-32gb.json` | Serve config: one GPU, 32K context, int8 KV, `spec 0`. |
| `configs/one-3060-32gb-mtp.json` | Same, for the MTP pack, `spec 2` (sweet spot). |
| `docs/3060-12gb-windows.md` | Full build/convert/run/troubleshooting guide. |
| `BENCHMARKS.md` | Measured numbers and the exact command. |

## What this fork changes in the source

- `tools/convert/mtp_fetch.py`: `REPO`/`PINNED` retargeted from `Qwen/Qwen3.8-Flash-Next`
  to `Qwen/Qwen4-35B-A3B`, and the Range downloader uses 8 MiB chunks with a 600 s socket
  timeout (the original 64 MiB chunks time out on slow links). Pass `--revision main` to
  skip the other model's SHA256 table.

- The Qwen4 prefill path requests unsplit cuBLASLt candidates and checks the workspace
  at each probe width. Its per-device layout and algorithm-check cache comes from
  [ea11eeeec](https://github.com/giocom/basalt-3060X2/commit/ea11eeeec63c186ebb1dd915b450d0579d6e5724).
- The device-planned MoE tail accepts Q4_K gate/up with Q4_K down. This covers the
  mixed Q4_K/Q6_K and Q4_K/Q4_K layers in A3B packs without changing the weights.
- The Qwen4 projection, hyper-connection and middle-chain kernels adapt the cooperative
  `cp.async` paths from [basalt-ada at 08869f32d](https://github.com/ilfarpro/basalt-ada/tree/08869f32dae84d3059af48bcbecdfcb2a37317a4/src/models/qwen4exp/kernels)
  to SM86. The fused read still checks the device and shared memory at startup.

## License

MIT, inherited from upstream. `LICENSE` and `THIRD_PARTY_LICENSES` are kept verbatim.
The Qwen4 weights are **not** included; they are Apache-2.0 (see the model card and `LICENSE` on Hugging Face).
