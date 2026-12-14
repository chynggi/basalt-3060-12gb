# Basalt 3060 12GB

> NVIDIA RTX 3060 12GB(Ampere, sm_86) 한 장과 32GB RAM용 MIT 포크입니다. MTP(spec 2)로 Windows에서 최대 83.6 tok/s(struct) / 56.1 tok/s(conv)를 달성하며 SSD 읽기는 0%입니다。

**측정 결과** — basalt-bench 엔진 타이밍, --spec 0 / --spec 2 (MTP), kv int8, 테스트당 n=1.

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

## 무엇인가

- sm_86 포팅은 giocom/basalt-3060X2(브랜치 sm86-rtx3060, 커밋 6b354c3)에서 왔고, 2x RTX 3060 + 125GB RAM에서 검증되었습니다.
- 이 포크는 Windows 네이티브 MSVC 빌드 스크립트, 단일 카드 설정, Qwen4 GGUF 변환기, 측정값을 추가합니다.
- 엔진 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT 라이선스. 모델 가중치는 포함되지 않습니다.

## 요구 사항

- Windows 10/11 x64와 CUDA 13을 지원하는 NVIDIA 드라이버(검증: 616.92).
- CUDA 13 런타임 DLL cublas64_13.dll, cublasLt64_13.dll 및 VC++ 2015-2022 x64 런타임.
- 이 포크로 Qwen4-35B-A3B Q4를 돌리는 검증된 최소 메모리는 32GB입니다.

## 알려진 한계

- 32GB에서는 32K 프리필이 RAM 가드에 걸릴 수 있습니다. 16K는 안정적입니다. --ram-reserve-mib를 낮추거나 --mmap-experts를 쓰세요.
- Xeon E5 v3에는 AVX-512가 없어 CPU 전문가 풀이 AVX2로 돌며 2x3060 기준보다 느립니다.
- 기본 팩에는 MTP 드래프터가 포함되지 않습니다. 완성된 MTP 팩은 Hugging Face에 있고 변환 방법은 docs에 있습니다.

## 링크

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*이 페이지의 표준본은 영어입니다.*
