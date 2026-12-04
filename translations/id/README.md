# Basalt 3060 12GB

> Fork MIT siap pakai dari mesin inferensi Basalt untuk satu NVIDIA RTX 3060 12GB (Ampere, sm_86) dengan 32GB RAM. Menjalankan Qwen4-35B-A3B Q4_K_M pada 44-52 tok/s di Windows: 39% pakar di VRAM dan 0% dibaca dari SSD.

**Hasil terukur** — Waktu mesin dari basalt-bench, --spec 0, kv int8, n=1 per uji.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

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
- MTP (decoding spekulatif) belum ada di paket bawaan; tensor drafter dan resepnya ada di docs.

## Tautan

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*Versi kanonis halaman ini adalah bahasa Inggris.*
