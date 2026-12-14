# Basalt 3060 12GB

> ਇੱਕ NVIDIA RTX 3060 12GB (Ampere, sm_86) ਅਤੇ 32GB RAM ਲਈ ਤਿਆਰ MIT ਫੋਰਕ। MTP (spec 2) ਨਾਲ Windows 'ਤੇ 83.6 tok/s (struct) / 56.1 tok/s (conv) ਤੱਕ; SSD ਤੋਂ 0% ਪੜ੍ਹਿਆ ਜਾਂਦਾ ਹੈ।

**ਮਾਪੇ ਨਤੀਜੇ** — basalt-bench ਇੰਜਣ ਟਾਈਮਿੰਗ, --spec 0 / --spec 2 (MTP), kv int8, ਪ੍ਰਤੀ ਟੈਸਟ n=1.

| test | tok/s | note |
| --- | ---: | --- |
| conv (MTP spec 2) | 56.1 | 1,053 tokens, 75.6% accept |
| struct (MTP spec 2) | 83.6 | 7,230 tokens, 87.6% accept |
| prose (MTP spec 2) | 61.3 | 1,200 tokens, 70.9% accept |
| conv (baseline spec 0) | 43.9 | 1,048 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,183 / 2,005 | engine / wall |
| Linux conv (MTP spec 3) | 64 | second host, CUDA 13.5, n=1 |
| Linux struct (MTP spec 3) | 93 | same host |
| Linux prose (MTP spec 3) | 63 | same host |
| Linux struct (MTP spec 8) | 117 | structured-output peak |
| Linux prefill 16384 | 2,632 | engine, spec 3 |

## ਇਹ ਕੀ ਹੈ

- sm_86 ਪੋਰਟ giocom/basalt-3060X2 (ਸ਼ਾਖਾ sm86-rtx3060, ਕਮਿਟ 6b354c3) ਤੋਂ ਆਇਆ ਹੈ; ਉੱਥੇ ਇਹ 2x RTX 3060 + 125GB RAM 'ਤੇ ਜਾਂਚਿਆ ਗਿਆ।
- ਇਹ ਫੋਰਕ Windows ਲਈ MSVC ਬਿਲਡ ਸਕ੍ਰਿਪਟ, ਸਿੰਗਲ-ਕਾਰਡ ਕੌਂਫਿਗ, Qwen4 GGUF ਕਨਵਰਟਰ ਅਤੇ ਮਾਪੇ ਹੋਏ ਅੰਕੜੇ ਜੋੜਦਾ ਹੈ।
- ਇੰਜਣ 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT ਲਾਇਸੰਸ। ਮਾਡਲ ਵੇਟ ਸ਼ਾਮਲ ਨਹੀਂ ਹਨ।

## ਲੋੜਾਂ

- Windows 10/11 x64 ਅਤੇ CUDA 13 ਦਾ ਸਮਰਥਨ ਕਰਨ ਵਾਲਾ NVIDIA ਡਰਾਈਵਰ (ਟੈਸਟ: 616.92)।
- CUDA 13 ਰਨਟਾਈਮ DLL cublas64_13.dll ਅਤੇ cublasLt64_13.dll, ਨਾਲ VC++ 2015-2022 x64 ਰਨਟਾਈਮ।
- ਇਸ ਫੋਰਕ ਨਾਲ Qwen4-35B-A3B Q4 ਲਈ 32GB RAM ਟੈਸਟ ਕੀਤੀ ਘੱਟੋ-ਘੱਟ ਲੋੜ ਹੈ।

## ਜਾਣੀਆਂ ਸੀਮਾਵਾਂ

- 32GB 'ਤੇ 32K ਪ੍ਰੀਫਿਲ ਇੰਜਣ ਦੇ RAM ਗਾਰਡ ਨਾਲ ਟਕਰਾ ਸਕਦਾ ਹੈ; 16K ਸਥਿਰ ਹੈ। --ram-reserve-mib ਘਟਾਓ ਜਾਂ --mmap-experts ਵਰਤੋ।
- Xeon E5 v3 ਵਿੱਚ AVX-512 ਨਹੀਂ: CPU ਐਕਸਪਰਟ ਪੂਲ AVX2 'ਤੇ ਚੱਲਦਾ ਹੈ ਅਤੇ 2x3060 ਹਵਾਲੇ ਨਾਲੋਂ ਹੌਲੀ ਹੈ।
- ਬੇਸ ਪੈਕ ਵਿੱਚ MTP ਡਰਾਫਟਰ ਨਹੀਂ; ਤਿਆਰ MTP ਪੈਕ Hugging Face 'ਤੇ ਹੈ ਅਤੇ ਕਨਵਰਜ਼ਨ ਰੈਸਿਪੀ docs ਵਿੱਚ ਹੈ।

## ਲਿੰਕ

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*ਇਸ ਪੰਨੇ ਦਾ ਅਧਿਕਾਰਤ ਸੰਸਕਰਣ ਅੰਗਰੇਜ਼ੀ ਹੈ।*
