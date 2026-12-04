# Basalt 3060 12GB

> 面向单张 NVIDIA RTX 3060 12GB（Ampere，sm_86）与 32GB 内存的开箱即用 MIT 分支。在 Windows 上以 44-52 tok/s 解码 Qwen4-35B-A3B Q4_K_M：39% 专家权重驻留显存，0% 从 SSD 读取。

**实测结果** — 数据来自 basalt-bench 引擎计时，--spec 0，kv int8，每项 n=1。

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

## 这是什么

- sm_86 移植来自 giocom/basalt-3060X2（分支 sm86-rtx3060，提交 6b354c3），已在 2 张 3060 + 125GB 内存上验证。
- 本分支新增 Windows 原生 MSVC 构建脚本、单卡配置、Qwen4 GGUF 转换器和单卡实测数据。
- 引擎 0.6.2、CUDA 13.0.48、MSVC 19.44、C++/CUDA、MIT 许可；不含模型权重。

## 环境要求

- Windows 10/11 x64，支持 CUDA 13 的 NVIDIA 驱动（实测 616.92）。
- CUDA 13 运行库 cublas64_13.dll 与 cublasLt64_13.dll，以及 VC++ 2015-2022 x64 运行库。
- 32GB 内存是本分支运行 Qwen4-35B-A3B Q4 的实测最低配置。

## 已知限制

- 32GB 内存下 32K 预填充可能触发引擎内存保护；16K 稳定。可降低 --ram-reserve-mib 或启用 --mmap-experts。
- Xeon E5 v3 无 AVX-512：CPU 专家池走 AVX2，比 2x3060 参考机慢。
- MTP（投机解码）尚未进入默认包；草稿张量与转换步骤见 docs。

## 链接

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*本页以英文版为准。*
