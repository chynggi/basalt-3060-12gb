# Basalt 3060 12GB

> NVIDIA RTX 3060 12GB（Ampere、sm_86）1枚と 32GB メモリ向けの MIT フォークです。MTP（spec 2）で Windows 上 Qwen4-35B-A3B Q4_K_M を最大 83.6 tok/s（struct）/ 56.1 tok/s（conv）で実行し、SSD からの読み取りは 0% です。

**実測結果** — basalt-bench のエンジン計測、--spec 0 / --spec 2 (MTP)、kv int8、各テスト n=1。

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
- ベースパックには MTP ドラフタが含まれません。既成の MTP パックは Hugging Face にあり、変換手順は docs にあります。

## リンク

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*このページの正典は英語版です。*
