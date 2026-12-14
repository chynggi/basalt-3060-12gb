# Basalt 3060 12GB

> Fork MIT prêt à l'emploi du moteur Basalt pour une NVIDIA RTX 3060 12GB (Ampere, sm_86) avec 32GB de RAM. Avec MTP (spec 2) il atteint 83.6 tok/s (struct) / 56.1 tok/s (conv) sous Windows ; 0% lu depuis le SSD.

**Résultats mesurés** — Temps moteur via basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 par test.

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

## Présentation

- Le port sm_86 vient de giocom/basalt-3060X2 (branche sm86-rtx3060, commit 6b354c3), validé là-bas sur 2x RTX 3060 + 125GB de RAM.
- Ce fork ajoute un script de build MSVC natif Windows, des configs mono-carte, un convertisseur GGUF Qwen4 et des chiffres mesurés.
- Moteur 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, licence MIT. Aucun poids de modèle n'est inclus.

## Prérequis

- Windows 10/11 x64 avec un pilote NVIDIA compatible CUDA 13 (testé : 616.92).
- DLL runtime CUDA 13 : cublas64_13.dll et cublasLt64_13.dll, plus le runtime VC++ 2015-2022 x64.
- 32GB de RAM est le minimum testé pour Qwen4-35B-A3B Q4 avec ce fork.

## Limites connues

- Un prefill de 32K peut déclencher la protection RAM avec 32GB ; 16K est stable. Réduisez --ram-reserve-mib ou utilisez --mmap-experts.
- Pas d'AVX-512 sur Xeon E5 v3 : le pool d'experts CPU tourne en AVX2 et est plus lent que la référence 2x3060.
- Le pack de base n'inclut pas le drafter MTP ; le pack MTP prêt est sur Hugging Face et la recette de conversion est dans docs.

## Liens

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64-r2)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*La version canonique de cette page est l'anglaise.*
