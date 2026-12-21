# Muse-Glimmer-1.5-30B-NVFP4 — 2× RTX 3060 12GB (`sm_86`) 포팅 및 최적화 리포트

> **기준 베이스**: `upstream/main` (`v0.10.0+`, `208b5b203`) + `basalt-3060X2` `sm_86` 오버레이 (`sm86-v090`)
> **최종 검증일**: 2026-12-21

---

## 1. 하드웨어 및 실행 구성

| 항목 | 사양 / 설정 |
| :--- | :--- |
| **GPU** | 2× NVIDIA GeForce RTX 3060 12GB (`sm_86`, Ampere, 28 SMs/카드, 360 GB/s/카드, P2P `0↔1` 활성, TDP 170W) |
| **CPU / RAM** | Intel Core i9-10920X (12C, AVX-512 VNNI) / 182 GiB RAM |
| **CUDA / Driver** | CUDA 13.0.88 / Driver 615.71.09 |
| **모델 팩** | `Muse-Glimmer-1.5-30B-NVFP4.basalt` (`17.98 GiB`, Dense 30B, 52레이어, `n_embd=6656`, `n_ff=19968`) |
| **드래프터 / 비전** | DFlash-2 5레이어 (`1.74 GiB`, `spec=16`, 자동 활성) + ViT-G/14 (`1.61 GiB`, `--vision dynamic` RAM 스테이징) |
| **권장 실행 옵션** | `--gpu 0,1 --gpu-mode split --kv int8 --max-context 262144 --vram-reserve-mib 300 --vision dynamic` |

### 기동 시 메모리 배치 (로드 시간 `~6s`, 100% VRAM 상주)
- **텍스트 + DFlash-2 가중치**: 총 `16.33 GiB` (NVFP4 원형 바이트 그대로 2장 분산)
- **256K (`262144`) 컨텍스트 배치 (`--vram-reserve-mib 300`, `kv=int8`)**:
  - **GPU 0 (`cuda0`)**: 레이어 `0..22` (23층) + 임베딩 + 출력 헤드 + DFlash-2 드래프터 (`1.74 GiB`)
  - **GPU 1 (`cuda1`)**: 레이어 `23..51` (29층)
  - **KV 풀**: `4.55 GiB` (`592,739` 포지션 확보, `6.9 KiB/pos`, 256K 단일 슬롯 여유 충분)
- **128K (`131072`) 컨텍스트 배치 (`--vram-reserve-mib 300`, `kv=int8`)**:
  - **GPU 0 (`cuda0`)**: 레이어 `0..23` (24층) + 임베딩 + 헤드 + 드래프터
  - **GPU 1 (`cuda1`)**: 레이어 `24..51` (28층), KV 풀 `4.55 GiB` (`409,138` 포지션)

---

## 2. 적용된 `sm_86` 최적화 내역 (100% 무손실 · 패리티 검증 완료)

### 2.1 `sm_86` 포팅 (`5dc2ba17a`)
- **`src/models/museglimmer/kernels/attn_prompt.cu`**: `sm_90+` TMA/mbarrier 전용 FlashAttention에 `sm_86` 협력 로드 + `m16n8k16` FP16 Tensor Core 경로 구현 (`F16`/`I8`/`N4`/`F8`, 슬라이딩 링 + 글로벌 레이어 전부 지원).
- **`src/models/museglimmer/kernels/stq_prompt_mxfp8.cu`**: `sm_86` FP16 MMA 폴백 추가.
- **`src/kernels/cuda/window_gemm_nvfp4.cu`, `window_gemm.cuh`**: `TM = (BASALT_CUDA_CC >= 90)` 분기 및 TMA/mbarrier 가드 추가.

### 2.2 1차 최적화 — 스택 스필 제거 · `fp4_dense` 업그레이드 · 2-GPU 청크 파이프라이닝 (`f7f04123f`)
- **`include/basalt/kernels/narrow_bf16.cuh`**:
  - `kMag[8]` 배열이 유발하던 `ld.local` 스택 스필(`STACK: 16..32`, `REG: 255`, 점유율 1 block/SM)과 소프트웨어 FP8 변환을 레지스터 전용 `__byte_perm` PRMT LUT 및 퓨전 `e2m1x8_bf16x2_scaled`로 교체 (`narrow_bf16_parity`: 0 failures).
- **`src/kernels/cuda/window_gemm_nvfp4.cu`, `window_gemm.cuh`**:
  - `sm_86` 전용 타일·스테이지(`RS_W=64, MW_W=1, RS_WG=32, ST=3`, `CS==1` `minBlocks=2`)로 레지스터 압력 및 스택 스필 완전 제거 (`--spec 0` 디코드 `4.06 → 14.0 t/s`).
- **`src/prefill/fp4_dense.cu`**:
  - 기존 `sm_86` 경로에서 누락되어 있던 **`swiglu_quantize_static` 에필로그 버그**를 수정 (프리필 MLP 출력 손상 및 `prose` 조기 종료 해결).
  - `kernel_sm86`을 `128×128 / 64×128` 256스레드 `ldmatrix` FP16→FP32 Tensor Core + 2-stage 더블 버퍼링 + 0-스필 PRMT LUT로 업그레이드 (`~16 → 32.1 TFLOP/s`, `REG: 128, STACK: 0`).
- **`src/models/museglimmer/{prompt,drafter,split_run,split_forward,session_internal,session_prompt}.*`**:
  - 2-GPU `split` 프리필에서 기존 직렬 실행(`GPU 0 → 대기 → GPU 1`)을 **GPU 0(청크 k+1)과 GPU 1(청크 k) 동시 파이프라이닝**으로 전환.
  - GPU 1의 드래프터 탭(`L25, L37, L49`) 저장은 GPU 1 `PromptPath` 내 미사용 드래프터 영역을 재활용해 GPU 1 추가 VRAM 0바이트로 동작, 100% 비트 동일한 순서로 커밋.

### 2.3 2차 최적화 — FP16 MMA 디코드(`~313 GB/s`) · 스트립 분할 cuBLAS 프리필 (`f380eb4d4`)
- **`src/kernels/cuda/window_gemm.{cu,cuh}`, `window_gemm_nvfp4.cu`**:
  - `sm_86`의 16-wide XU 파이프(`cvt.rn.bf16x2.f32`) 병목을 없애기 위해, 커널 진입 전 1회(`~4 µs`, `ws.partial` 말단, CUDA 그래프 안전) BF16 활성화를 FP16으로 변환하고, NVFP4 가중치는 `E2M1→FP16` PRMT LUT + 하드웨어 `__hmul2` + `mma.m16n8k16.f32.f16.f16.f32`로 연산.
  - `NT==2`에서 `kAhead` 해제 및 `SwiGLU` `ST_G=2` 적용으로 3 blocks/SM 확보:
    - `wgemm down T=1`: **`296.2 GB/s` (360 GB/s의 82%)**
    - `wgemm swiglu T=1`: **`313.1 GB/s` (360 GB/s의 87%)**
    - `--spec 0` 엔드투엔드 디코드: **`48.0 ms/tok (20.85 t/s)`** — `split` 모드 360 GB/s 물리 하한(`47.2 ms`)의 **98% 도달**.
- **`src/prefill/fp4_dense.cu`, `cmake/cpu_prefill_libs.cmake`**:
  - `sm_86` 대형 배치(`tokens >= 128`)용 스트립 분할(`<=160 MiB` 스크래치, OOM 시 `kernel_sm86` 자동 폴백) `NVFP4→FP16` 디퀀트 + `cuBLAS FP16→FP32` + 퓨전 에필로그(`plain`/`add`/`bf16`/`swiglu`/`swiglu_quantize_static`) 추가 (단독 `42.2 TFLOP/s`, 실측 프리필 +13.2%, 170W TDP 지속 연산 상한 ~95% 도달).

---

## 3. 단계별 벤치마크 결과 (`basalt-bench`)

> 환경: 2× RTX 3060 12GB (`split`, `--kv int8`, `--max-context 131072`, `--vram-reserve-mib 300`, TDP 170W)

| 테스트 | 초기 포팅 (`5dc2ba17a`) | 1차 최적화 (`f7f04123f`) | **최종 (`f380eb4d4`)** | 초기 대비 |
| :--- | ---: | ---: | ---: | ---: |
| **`pp16384` (프리필)** | 287 t/s | 775 t/s | **853 t/s** *(wall 850)* | **2.97×** |
| **`tg conv` (대화)** | 18.7 t/s | 35.9 t/s | **50.5 t/s** *(acc 41.9%, dl 5.75)* | **2.70×** |
| **`tg struct` (코드/구조)** | 40.1 t/s | 141.3 t/s | **169.8 t/s** *(acc 97.6%, dl 14.52)* | **4.23×** |
| **`tg prose` (산문)** | 6.2 t/s *(조기종료)* | 27.4 t/s | **37.2 t/s** *(acc 32.1%, dl 4.40)* | **6.00×** |
| **`--spec 0` 단독 디코드** | 4.06 t/s (246.5 ms) | 14.0 t/s (71.4 ms) | **20.85 t/s (48.0 ms)** | **5.14×** |
| **DFlash-2 draft / verify** | 38.5 / 261.7 ms | 13.7 / 90.9 ms | **11.2 / 72.5 ms** | **3.61×** |

---

## 4. 패리티 검증 요약

- `narrow_bf16_parity`: **PASS** (0 failures)
- `fp4_dense_tma_test`: **PASS** (`plain max err 5.26e-08`, `swiglu_quantize_static` 비트 일치, `rows bitwise at 1, 1000, 1100: yes`)
- `bf16_chunk_test`: **PASS** (전 항목 비트 일치)
- `museglimmer_glue_parity` / `museglimmer_attn_parity` / `museglimmer_kv_nvfp4_parity` / `museglimmer_split_test`: **ALL PASS**
- 4,500토큰 멀티청크 그리디 검증: `--spec 0 == --spec 16` **16토큰 전체 비트 일치**

---

## 5. 실행 방법

### Docker Compose (`256K` 컨텍스트 권장)
```bash
cp .env-museglimmer30b.example .env-museglimmer30b
# API_KEY 설정 후 실행
docker compose --env-file .env-museglimmer30b up -d
```

### 참고: INT4 (`fractional_q4`) 체크포인트에 대해
- Meta의 `INT4` (`fractional_q4`, `group_size=256`, `weight_packed + weight_scale + weight_offset`) 체크포인트는 vLLM 전용 포맷이며, Basalt `museglimmer` 엔진은 순정 QAT **`NVFP4_PLANES`**와 **`STQ-Trellis (PAIR1)`**를 공식 지원합니다.
- Basalt에서는 이중 양자화 손실이 없는 순정 `Muse-Glimmer-1.5-30B-NVFP4.basalt` 사용을 권장합니다.

---

## 6. 고성능 `TP=2` (`--gpu-mode tensor`) 전용 브랜치 및 이미지

업스트림(`jesdga95/basalt`) 병합 충돌을 최소화하기 위해 `TP=2` 텐서 병렬 구현은 별도 브랜치와 전용 도커 이미지로 분리 관리합니다.

- **브랜치**: `sm86-muse-tp2` (`src/models/museglimmer/tp/` + `tp.cmake`)
- **도커 이미지**: `basalt:sm86-muse-tp2`
- **실행 설정**: `.env-museglimmer30b`에 아래 2줄 지정 (`GPU_MODE=split`로 되돌리면 `BASALT_IMAGE=basalt:sm86` 또는 생략)
  ```env
  BASALT_IMAGE=basalt:sm86-muse-tp2
  GPU_MODE=tensor
  ```
- **벤치마크 비교 (`262144` 컨텍스트, `kv=int8`, `vram-reserve=300`)**:
  - `pp16384`: `853 → 881 t/s` (`pp4500`: `901 t/s`)
  - `tg conv`: `50.5 → 67.6 t/s` (+34%)
  - `tg struct`: `169.8 → 264.7 t/s` (+56%)
  - `tg prose`: `37.2 → 53.2 t/s` (+43%)
  - `--spec 0`: `20.85 → 35.0 t/s` (+68%)
