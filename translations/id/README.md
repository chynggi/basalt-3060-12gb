# Basalt 3060 12GB

> Fork MIT Basalt untuk satu NVIDIA RTX 3060 12GB (Ampere, sm_86) dengan 32GB RAM. Dengan MTP (spec 2) mencapai 83.6 tok/s (struct) / 56.1 tok/s (conv) di Windows; 0% dibaca dari SSD.

**Hasil terukur** — Waktu mesin dari basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 per uji.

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

## Apa ini

- Port sm_86 berasal dari giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), diuji di sana pada 2x RTX 3060 + 125GB RAM.
- Fork ini menambahkan skrip build MSVC native Windows, konfigurasi satu kartu, konverter GGUF Qwen4, dan angka terukur.
- Mesin 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, lisensi MIT. Bobot model tidak disertakan.

## Kebutuhan

- Windows 10/11 x64 dengan driver NVIDIA yang mendukung CUDA 13 (diuji: 616.92).
- DLL runtime CUDA 13: cublas64_13.dll dan cublasLt64_13.dll, plus runtime VC++ 2015-2022 x64.
- 32GB RAM adalah minimum teruji untuk Qwen4-35B-A3B Q4 dengan fork ini.

## Batasan yang diketahui

- Prefill 32K dapat memicu pengaman RAM pada 32GB; 16K stabil. Turunkan --ram-reserve-mib atau pakai --mmap-experts.
- Xeon E5 v3 tidak punya AVX-512: kumpulan pakar CPU berjalan di AVX2 dan lebih lambat dari referensi 2x3060.
- Paket dasar tidak menyertakan drafter MTP; paket MTP siap pakai ada di Hugging Face dan resep konversinya ada di docs.

## Tautan

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Versi kanonis halaman ini adalah bahasa Inggris.*
