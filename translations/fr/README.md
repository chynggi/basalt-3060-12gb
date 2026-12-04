# Basalt 3060 12GB

> Un fork prêt à l'emploi, sous licence MIT, du moteur Basalt pour une NVIDIA RTX 3060 12GB (Ampere, sm_86) avec 32GB de RAM. Il fait tourner Qwen4-35B-A3B Q4_K_M à 44-52 tok/s sous Windows : 39% des experts en VRAM, 0% lus depuis le SSD.

**Résultats mesurés** — Temps moteur via basalt-bench, --spec 0, kv int8, n=1 par test.

| test | tok/s | note |
| --- | ---: | --- |
| conv | 43.9 | 1,048 tokens |
| struct | 51.9 | 7,230 tokens |
| prose | 51.5 | 1,200 tokens |
| prefill 4096 | 1,177 / 1,093 | engine / wall |
| prefill 16384 | 2,165 / 1,920 | engine / wall |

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
- MTP (décodage spéculatif) n'est pas encore dans le pack par défaut ; tenseurs et recette sont dans docs.

## Liens

- [GitHub](https://github.com/ildargiv/basalt-3060-12gb)
- [Windows x64 release](https://github.com/ildargiv/basalt-3060-12gb/releases/tag/v0.6.2-sm86-win64)
- [Benchmark flight log](https://github.com/ildargiv/rtx3060-strata-tuning)

*La version canonique de cette page est l'anglaise.*
