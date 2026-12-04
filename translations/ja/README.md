# Basalt 3060 12GB

> NVIDIA RTX 3060 12GB（Ampere、sm_86）1枚と 32GB メモリ向けの、すぐ使える MIT フォークです。Windows 上で Qwen4-35B-A3B Q4_K_M を 44-52 tok/s でデコードし、専門家の 39% を VRAM に、0% を SSD から読みます。

**実測結果** — basalt-bench のエンジン計測、--spec 0、kv int8、各テスト n=1。

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

## 概要

- sm_86 対応は giocom/basalt-3060X2（ブランチ sm86-rtx3060、コミット 6b354c3）由来で、2x RTX 3060 + 125GB メモリで検証済みです。
- このフォークは Windows ネイティブの MSVC ビルド、1枚用設定、Qwen4 GGUF 変換、実測値を追加します。
- エンジン 0.6.2、CUDA 13.0.48、MSVC 19.44、C++/CUDA、MIT ライセンス。モデル重みは含みません。

## 要件

- Windows 10/11 x64 と CUDA 13 対応の NVIDIA ドライバ（検証: 616.92）。
- CUDA 13 ランタイム DLL（cublas64_13.dll、cublasLt64_13.dll）と VC++ 2015-2022 x64 ランタイム。
- 32GB メモリが、このフォークで Qwen4-35B-A3B Q4 を動かす検証済みの最小構成です。

## 既知の制限

- 32GB 環境では 32K プリフィルが RAM ガードに掛かることがあります。16K は安定。--ram-reserve-mib を下げるか --mmap-experts を使います。
- Xeon E5 v3 は AVX-512 非対応のため、CPU の専門家プールは AVX2 で動作し 2x3060 の参考値より遅くなります。
- MTP（投機的デコード）は既定パックに未収録です。ドラフタのテンソルと手順は docs にあります。

## リンク

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*このページの正典は英語版です。*
