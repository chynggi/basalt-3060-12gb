# Basalt 3060 12GB

> Bản fork MIT của engine Basalt cho một NVIDIA RTX 3060 12GB (Ampere, sm_86) với 32GB RAM. Với MTP (spec 2) đạt 83.6 tok/s (struct) / 56.1 tok/s (conv) trên Windows; 0% đọc từ SSD.

**Kết quả đo** — Thời gian từ engine qua basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 mỗi bài.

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

## Đây là gì

- Bản port sm_86 đến từ giocom/basalt-3060X2 (nhánh sm86-rtx3060, commit 6b354c3), đã kiểm chứng trên 2x RTX 3060 + 125GB RAM.
- Fork này bổ sung script build MSVC gốc Windows, cấu hình một card, bộ chuyển GGUF Qwen4 và số đo thực tế.
- Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, giấy phép MIT. Không kèm trọng số mô hình.

## Yêu cầu

- Windows 10/11 x64 với driver NVIDIA hỗ trợ CUDA 13 (đã thử: 616.92).
- DLL runtime CUDA 13: cublas64_13.dll và cublasLt64_13.dll, cùng runtime VC++ 2015-2022 x64.
- 32GB RAM là mức tối thiểu đã thử cho Qwen4-35B-A3B Q4 với fork này.

## Giới hạn đã biết

- Prefill 32K có thể chạm chốt RAM trên 32GB; 16K ổn định. Giảm --ram-reserve-mib hoặc dùng --mmap-experts.
- Xeon E5 v3 không có AVX-512: pool chuyên gia CPU chạy AVX2 và chậm hơn mốc 2x3060.
- Gói cơ bản không có MTP drafter; gói MTP sẵn có trên Hugging Face và công thức chuyển đổi nằm trong docs.

## Liên kết

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Bản tiếng Anh là bản chuẩn của trang này.*
