#!/usr/bin/env python3
"""Build the SEO/GEO site and translations for basalt-3060-12gb.

One source of truth: LANG below. The script writes
  site/index.html, site/<code>/index.html, site/assets/style.css,
  site/robots.txt, site/sitemap.xml, site/llms.txt, site/llms-full.txt,
  site/404.html, translations/<code>/README.md

Run: python tools/build_site.py
"""
import html
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BASE = os.environ.get("SITE_BASE_URL", "https://ildargiv.github.io/basalt-3060-12gb").rstrip("/")
REPO = "https://github.com/ildargiv/basalt-3060-12gb"
RELEASE = REPO + "/releases/tag/v0.6.2-sm86-win64-r2"
LINUX_RELEASE = REPO + "/releases/tag/v0.6.2-sm86-linux64"
BENCH_LOG = "https://github.com/ildargiv/rtx3060-strata-tuning"
DATE = "2026-12-11"
PUBLISHED = "2026-12-04"   # when the site and the numbers first went out

OG = {
    "en": "en_US", "zh-Hans": "zh_CN", "hi": "hi_IN", "es": "es_ES", "ar": "ar_AR",
    "pt": "pt_BR", "ru": "ru_RU", "ja": "ja_JP", "fr": "fr_FR", "de": "de_DE",
    "id": "id_ID", "bn": "bn_IN", "ur": "ur_PK", "ko": "ko_KR", "tr": "tr_TR", "vi": "vi_VN",
    "mr": "mr_IN", "te": "te_IN", "sw": "sw_KE", "ha": "ha_NG", "pa": "pa_IN",
    "tl": "tl_PH", "ta": "ta_IN", "fa": "fa_IR", "pcm": "en_NG",
}

# The test-bench photo's caption, in each language (the photo itself is assets/rtx3060-12gb.jpg).
BENCH = {
    "en": "Test bench: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "ar": "منصة الاختبار: ASUS GeForce RTX 3060 12 GB (sm_86، 170 واط)، Intel Xeon E5-2673 v3، 32 غيغابايت DDR4، Windows 10.",
    "bn": "টেস্ট বেঞ্চ: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10।",
    "de": "Testaufbau: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "es": "Banco de pruebas: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "fr": "Banc de test : ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 Go DDR4, Windows 10.",
    "hi": "टेस्ट बेंच: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10।",
    "id": "Meja uji: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "ja": "テスト環境：ASUS GeForce RTX 3060 12 GB（sm_86、170 W）、Intel Xeon E5-2673 v3、32 GB DDR4、Windows 10。",
    "ko": "테스트 벤치: ASUS GeForce RTX 3060 12 GB(sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "pt": "Bancada de testes: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "ru": "Тестовый стенд: ASUS GeForce RTX 3060 12 GB (sm_86, 170 Вт), Intel Xeon E5-2673 v3, 32 ГБ DDR4, Windows 10.",
    "tr": "Test düzeneği: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "ur": "ٹیسٹ بینچ: ASUS GeForce RTX 3060 12 GB (sm_86، 170 W)، Intel Xeon E5-2673 v3، 32 GB DDR4، Windows 10۔",
    "vi": "Bàn thử: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "zh-Hans": "测试平台：ASUS GeForce RTX 3060 12 GB（sm_86，170 W）、Intel Xeon E5-2673 v3、32 GB DDR4、Windows 10。",
    "mr": "चाचणी सेटअप: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "te": "పరీక్షా వేదిక: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "sw": "Kitanda cha majaribio: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "ha": "Wurin gwaji: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "pa": "ਟੈਸਟ ਬੈਂਚ: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "tl": "Test bench: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "ta": "சோதனை அமைப்பு: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
    "fa": "میز آزمون: ASUS GeForce RTX 3060 12 GB (sm_86، 170 وات)، Intel Xeon E5-2673 v3، 32 گیگابایت DDR4، Windows 10.",
    "pcm": "Test bench: ASUS GeForce RTX 3060 12 GB (sm_86, 170 W), Intel Xeon E5-2673 v3, 32 GB DDR4, Windows 10.",
}

# Numbers are identical in every language (they are measurements, not prose).
ROWS = [
    ("conv (MTP spec 2)", "56.1", "1,053 tokens, 75.6% accept"),
    ("struct (MTP spec 2)", "83.6", "7,230 tokens, 87.6% accept"),
    ("prose (MTP spec 2)", "61.3", "1,200 tokens, 70.9% accept"),
    ("conv (baseline spec 0)", "43.9", "1,048 tokens"),
    ("prefill 4096", "1,177 / 1,093", "engine / wall"),
    ("prefill 16384", "2,183 / 2,005", "engine / wall"),
    ("Linux conv (MTP spec 3)", "64", "second host, CUDA 13.5, n=1"),
    ("Linux struct (MTP spec 3)", "93", "same host"),
    ("Linux prose (MTP spec 3)", "63", "same host"),
    ("Linux struct (MTP spec 8)", "117", "structured-output peak"),
    ("Linux prefill 16384", "2,632", "engine, spec 3"),
]

LANG = {
"en": dict(
    name="English", dir="ltr",
    title="Basalt on RTX 3060 12GB: Qwen4-35B-A3B up to 117 tok/s",
    desc="MIT fork of Basalt for one RTX 3060 12GB and 32GB RAM on Windows and Linux: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, up to 117 tok/s struct decode, measured numbers.",
    h1="Basalt 3060 12GB",
    lead="A turnkey, MIT-licensed fork of the Basalt inference engine for one NVIDIA RTX 3060 12GB (Ampere, sm_86) with 32GB of RAM. With the MTP drafter it runs Qwen4-35B-A3B Q4_K_M at up to 83.6 tok/s struct / 56.1 tok/s conv on Windows (spec 2) and 64 / 93 / 63 tok/s conv / struct / prose on Linux (spec 3, CUDA 13.5), peaking at 117 tok/s struct (spec 8), with 0% of experts read from the SSD.",
    what_h="What it is", what=[
        "The sm_86 port comes from giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), validated there on 2x RTX 3060 + 125GB RAM.",
        "This fork adds native Windows MSVC and Linux build scripts, one-card configs, a Qwen4 GGUF converter, and measured numbers for a single card.",
        "Engine 0.6.2, C++/CUDA, MIT license: MSVC 19.44 with CUDA 13.0.48 on Windows, gcc 16 with CUDA 13.5 on Linux. No model weights are shipped.",
    ],
    perf_h="Measured results", perf_caption="Engine timings from basalt-bench, kv int8, n=1 per fixture. MTP = speculative decoding; spec 2 is the Windows sweet spot. Linux rows: a second host, same GPU model, Xeon E5-2673 v3, 62 GB RAM, CUDA 13.5.",
    req_h="Requirements", req=[
        "Windows 10/11 x64 or Linux x64 with an NVIDIA driver that supports CUDA 13 (tested: 616.92 on Windows, 620.73 on Linux).",
        "CUDA 13 runtime: cublas64_13.dll and cublasLt64_13.dll plus the VC++ 2015-2022 x64 runtime on Windows; libcudart.so.13, libcublas.so.13 and libcublasLt.so.13 on Linux (system toolkit or pip wheels, see the Linux guide).",
        "32GB of system RAM is the tested minimum for Qwen4-35B-A3B Q4 with this fork.",
    ],
    lim_h="Known limits", lim=[
        "32K prefill can trip the engine RAM guard on 32GB; 16K is stable. Lower --ram-reserve-mib or use --mmap-experts.",
        "No AVX-512 on Xeon E5 v3: the CPU expert pool runs on AVX2 and is slower than the 2x3060 reference.",
        "The base pack ships without the MTP drafter; the ready-made MTP pack is on Hugging Face, and the conversion recipe is in docs.",
    ],
    links_h="Links", canon="English is the canonical version of this page.",
    faq_h="FAQ", faq=[
        ("Does Qwen4-35B-A3B fit on a 12GB card?", "Not in VRAM alone. With this fork the experts are split 39% VRAM / 61% page-locked RAM, and nothing is read from the SSD during decode."),
        ("What decode speed should I expect?", "Windows, MTP pack at spec 2: 56.1 tok/s conv, 83.6 tok/s struct, 61.3 tok/s prose (n=1); baseline without MTP (spec 0): 43.9 / 51.9 / 51.5 tok/s. Linux (CUDA 13.5, 62 GB RAM), same pack: 64 / 93 / 63 tok/s at spec 3 and 117 tok/s struct at spec 8 (n=1). Measured on one RTX 3060 12GB, kv int8."),
        ("Why is --spec 8 slower without a drafter?", "An empty verify window costs about 3.7x: 11.77 tok/s instead of ~44. Use --spec 0 for a baseline, and --spec 2/4/8 only with an MTP pack."),
        ("Which spec window is best?", "On the Windows host spec 2 was the sweet spot (best overall). On the Linux host spec 3 balanced best (64 / 93 / 63) and spec 8 won structured output (117 tok/s, +26% over spec 2) for 1 tok/s less conv. Always measure on your workload."),
        ("Is this the official Basalt build?", "No. It is an MIT fork of giocom/basalt-3060X2, which ports upstream Basalt to sm_86. Self-built binaries and packs are slower than official .basalt releases."),
    ],
),
"zh-Hans": dict(
    name="简体中文", dir="ltr",
    title="单卡 RTX 3060 12GB 跑 Basalt：Qwen4-35B-A3B 最高 84 tok/s",
    desc="面向单张 RTX 3060 12GB 与 32GB 内存的 MIT 许可 Basalt 分支：sm_86、Qwen4-35B-A3B Q4_K_M + MTP，最高 83.6 tok/s，数据可复现。",
    h1="Basalt 3060 12GB",
    lead="面向单张 NVIDIA RTX 3060 12GB（Ampere，sm_86）与 32GB 内存的开箱即用 MIT 分支。启用 MTP（spec 2）后在 Windows 上最高 83.6 tok/s（struct）/ 56.1 tok/s（对话），0% 从 SSD 读取。",
    what_h="这是什么", what=[
        "sm_86 移植来自 giocom/basalt-3060X2（分支 sm86-rtx3060，提交 6b354c3），已在 2 张 3060 + 125GB 内存上验证。",
        "本分支新增 Windows 原生 MSVC 构建脚本、单卡配置、Qwen4 GGUF 转换器和单卡实测数据。",
        "引擎 0.6.2、CUDA 13.0.48、MSVC 19.44、C++/CUDA、MIT 许可；不含模型权重。",
    ],
    perf_h="实测结果", perf_caption="数据来自 basalt-bench 引擎计时，--spec 0 / --spec 2 (MTP)，kv int8，每项 n=1。",
    req_h="环境要求", req=[
        "Windows 10/11 x64，支持 CUDA 13 的 NVIDIA 驱动（实测 616.92）。",
        "CUDA 13 运行库 cublas64_13.dll 与 cublasLt64_13.dll，以及 VC++ 2015-2022 x64 运行库。",
        "32GB 内存是本分支运行 Qwen4-35B-A3B Q4 的实测最低配置。",
    ],
    lim_h="已知限制", lim=[
        "32GB 内存下 32K 预填充可能触发引擎内存保护；16K 稳定。可降低 --ram-reserve-mib 或启用 --mmap-experts。",
        "Xeon E5 v3 无 AVX-512：CPU 专家池走 AVX2，比 2x3060 参考机慢。",
        "基础包不含 MTP 草稿器；现成的 MTP 包在 Hugging Face 上，转换步骤见 docs。",
    ],
    links_h="链接", canon="本页以英文版为准。",
),
"hi": dict(
    name="हिन्दी", dir="ltr",
    title="RTX 3060 12GB पर Basalt: Qwen4-35B-A3B, 84 tok/s तक",
    desc="एक RTX 3060 12GB और 32GB RAM के लिए MIT लाइसेंस वाला Basalt फोर्क: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s तक, मापे गए आंकड़े।",
    h1="Basalt 3060 12GB",
    lead="एक NVIDIA RTX 3060 12GB (Ampere, sm_86) और 32GB RAM के लिए MIT फोर्क। MTP (spec 2) के साथ Windows पर 83.6 tok/s (struct) / 56.1 tok/s (conv) तक; 0% SSD से पढ़ा जाता है।",
    what_h="यह क्या है", what=[
        "sm_86 पोर्ट giocom/basalt-3060X2 (ब्रांच sm86-rtx3060, कमिट 6b354c3) से है, जहाँ इसे 2x RTX 3060 + 125GB RAM पर जाँचा गया।",
        "यह फोर्क Windows MSVC बिल्ड स्क्रिप्ट, सिंगल-कार्ड कॉन्फ़िग, Qwen4 GGUF कन्वर्टर और मापे गए आंकड़े जोड़ता है।",
        "इंजन 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT लाइसेंस। मॉडल वेट शामिल नहीं हैं।",
    ],
    perf_h="मापे गए परिणाम", perf_caption="basalt-bench इंजन टाइमिंग, --spec 0 / --spec 2 (MTP), kv int8, प्रति टेस्ट n=1।",
    req_h="आवश्यकताएँ", req=[
        "Windows 10/11 x64 और CUDA 13 समर्थन वाला NVIDIA ड्राइवर (परीक्षित: 616.92)।",
        "CUDA 13 रनटाइम DLL cublas64_13.dll और cublasLt64_13.dll, साथ में VC++ 2015-2022 x64 रनटाइम।",
        "इस फोर्क के साथ Qwen4-35B-A3B Q4 के लिए 32GB RAM परीक्षित न्यूनतम है।",
    ],
    lim_h="ज्ञात सीमाएँ", lim=[
        "32GB पर 32K प्रीफिल इंजन के RAM गार्ड से टकरा सकता है; 16K स्थिर है। --ram-reserve-mib घटाएँ या --mmap-experts दें।",
        "Xeon E5 v3 में AVX-512 नहीं है: CPU एक्सपर्ट पूल AVX2 पर चलता है और 2x3060 संदर्भ से धीमा है।",
        "बेस पैक में MTP ड्राफ्टर नहीं है; तैयार MTP पैक Hugging Face पर है, और कन्वर्ज़न रेसिपी docs में है।",
    ],
    links_h="लिंक", canon="इस पृष्ठ का आधिकारिक संस्करण अंग्रेज़ी है।",
),
"es": dict(
    name="Español", dir="ltr",
    title="Basalt en RTX 3060 12GB: Qwen4-35B-A3B hasta 84 tok/s",
    desc="Fork MIT de Basalt para una RTX 3060 12GB y 32GB de RAM en Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, hasta 83.6 tok/s, cifras medidas.",
    h1="Basalt 3060 12GB",
    lead="Un fork MIT listo para usar del motor Basalt para una NVIDIA RTX 3060 12GB (Ampere, sm_86) con 32GB de RAM. Con MTP (spec 2) alcanza hasta 83.6 tok/s (struct) / 56.1 tok/s (conv) en Windows; 0% leído del SSD.",
    what_h="Qué es", what=[
        "El port a sm_86 viene de giocom/basalt-3060X2 (rama sm86-rtx3060, commit 6b354c3), validado allí en 2x RTX 3060 + 125GB de RAM.",
        "Este fork añade un script de compilación MSVC nativo para Windows, configuraciones de una tarjeta, un conversor GGUF de Qwen4 y cifras medidas.",
        "Motor 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, licencia MIT. No incluye pesos del modelo.",
    ],
    perf_h="Resultados medidos", perf_caption="Tiempos del motor con basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 por prueba.",
    req_h="Requisitos", req=[
        "Windows 10/11 x64 con un driver NVIDIA compatible con CUDA 13 (probado: 616.92).",
        "DLL de runtime CUDA 13: cublas64_13.dll y cublasLt64_13.dll, más el runtime VC++ 2015-2022 x64.",
        "32GB de RAM es el mínimo probado para Qwen4-35B-A3B Q4 con este fork.",
    ],
    lim_h="Límites conocidos", lim=[
        "El prefill de 32K puede activar el guard de RAM con 32GB; 16K es estable. Baja --ram-reserve-mib o usa --mmap-experts.",
        "El Xeon E5 v3 no tiene AVX-512: el pool de expertos en CPU usa AVX2 y es más lento que la referencia 2x3060.",
        "El paquete base no incluye el drafter MTP; el paquete MTP listo está en Hugging Face y la receta de conversión está en docs.",
    ],
    links_h="Enlaces", canon="La versión canónica de esta página es la inglesa.",
),
"ar": dict(
    name="العربية", dir="rtl",
    title="Basalt على RTX 3060 12GB: Qwen4-35B-A3B حتى 84 tok/s",
    desc="نسخة MIT من محرك Basalt لبطاقة RTX 3060 12GB و32GB ذاكرة على Windows: sm_86، Qwen4-35B-A3B Q4_K_M + MTP، حتى 83.6 tok/s، أرقام مقيسة.",
    h1="Basalt 3060 12GB",
    lead="نسخة MIT من محرك Basalt لبطاقة NVIDIA RTX 3060 12GB (Ampere، sm_86) مع 32GB ذاكرة. مع MTP (spec 2) تصل إلى 83.6 tok/s (struct) / 56.1 tok/s (conv) على Windows؛ 0% قراءة من SSD.",
    what_h="ما هذا", what=[
        "منفذ sm_86 مأخوذ من giocom/basalt-3060X2 (فرع sm86-rtx3060، التزام 6b354c3)، وقد جُرّب هناك على بطاقتين و125GB ذاكرة.",
        "تضيف هذه النسخة سكربت بناء MSVC أصليًا لويندوز، وإعدادات لبطاقة واحدة، ومحوّل GGUF لـ Qwen4، وأرقامًا مقيسة.",
        "المحرك 0.6.2، CUDA 13.0.48، MSVC 19.44، C++/CUDA، رخصة MIT. لا تُضمَّن أوزان النموذج.",
    ],
    perf_h="نتائج مقيسة", perf_caption="توقيتات المحرك من basalt-bench، ‏--spec 0 / --spec 2 (MTP)، ‏kv int8، ‏n=1 لكل اختبار.",
    req_h="المتطلبات", req=[
        "Windows 10/11 x64 وتعريف NVIDIA يدعم CUDA 13 (المُختبَر: 616.92).",
        "مكتبتا CUDA 13: cublas64_13.dll وcublasLt64_13.dll، مع runtime ‏VC++ 2015-2022 x64.",
        "ذاكرة 32GB هي الحد الأدنى المُختبَر لـ Qwen4-35B-A3B Q4 مع هذه النسخة.",
    ],
    lim_h="حدود معروفة", lim=[
        "قد يُطلق prefill بحجم 32K حماية الذاكرة على 32GB؛ أما 16K فمستقر. خفّض --ram-reserve-mib أو استخدم --mmap-experts.",
        "لا يوجد AVX-512 في Xeon E5 v3: يعمل مجمّع الخبراء على AVX2 وهو أبطأ من مرجع 2x3060.",
        "الحزمة الأساسية لا تتضمن مدقق MTP؛ الحزمة الجاهزة على Hugging Face ووصفة التحويل في docs.",
    ],
    links_h="روابط", canon="النسخة الإنجليزية هي النسخة المرجعية لهذه الصفحة.",
),
"pt": dict(
    name="Português", dir="ltr",
    title="Basalt em RTX 3060 12GB: Qwen4-35B-A3B até 84 tok/s",
    desc="Fork MIT do Basalt para uma RTX 3060 12GB e 32GB de RAM no Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, até 83.6 tok/s, números medidos.",
    h1="Basalt 3060 12GB",
    lead="Fork MIT pronto para usar do motor Basalt para uma NVIDIA RTX 3060 12GB (Ampere, sm_86) com 32GB de RAM. Com MTP (spec 2) chega a 83.6 tok/s (struct) / 56.1 tok/s (conv) no Windows; 0% lido do SSD.",
    what_h="O que é", what=[
        "O port para sm_86 vem de giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), validado lá em 2x RTX 3060 + 125GB de RAM.",
        "Este fork adiciona script de build MSVC nativo para Windows, configs de uma placa, conversor GGUF do Qwen4 e números medidos.",
        "Motor 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, licença MIT. Não inclui pesos do modelo.",
    ],
    perf_h="Resultados medidos", perf_caption="Tempos do motor com basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 por teste.",
    req_h="Requisitos", req=[
        "Windows 10/11 x64 com driver NVIDIA compatível com CUDA 13 (testado: 616.92).",
        "DLLs de runtime CUDA 13: cublas64_13.dll e cublasLt64_13.dll, além do runtime VC++ 2015-2022 x64.",
        "32GB de RAM é o mínimo testado para Qwen4-35B-A3B Q4 com este fork.",
    ],
    lim_h="Limites conhecidos", lim=[
        "Prefill de 32K pode acionar a proteção de RAM com 32GB; 16K é estável. Reduza --ram-reserve-mib ou use --mmap-experts.",
        "O Xeon E5 v3 não tem AVX-512: o pool de especialistas na CPU usa AVX2 e é mais lento que a referência 2x3060.",
        "O pacote base não inclui o drafter MTP; o pacote MTP pronto está no Hugging Face e a receita de conversão está em docs.",
    ],
    links_h="Links", canon="A versão canônica desta página é a em inglês.",
),
"ru": dict(
    name="Русский", dir="ltr",
    title="Basalt на RTX 3060 12GB: Qwen4-35B-A3B до 117 ток/с",
    desc="MIT-форк Basalt для одной RTX 3060 12GB и 32 ГБ ОЗУ под Windows и Linux: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, до 117 ток/с (struct), измеренные цифры.",
    h1="Basalt 3060 12GB",
    lead="Готовый MIT-форк движка Basalt для одной NVIDIA RTX 3060 12GB (Ampere, sm_86) с 32 ГБ ОЗУ. С MTP-драфтером выдаёт до 83.6 ток/с (struct) / 56.1 ток/с (chat) под Windows (spec 2) и 64 / 93 / 63 ток/с (conv / struct / prose) под Linux (spec 3, CUDA 13.5) с пиком 117 ток/с struct (spec 8); 0% экспертов читается с SSD.",
    what_h="Что это", what=[
        "Порт sm_86 взят из giocom/basalt-3060X2 (ветка sm86-rtx3060, коммит 6b354c3), где он проверен на 2x RTX 3060 и 125 ГБ ОЗУ.",
        "Этот форк добавляет нативные скрипты сборки MSVC (Windows) и Linux, конфиги на одну карту, конвертер GGUF Qwen4 и измеренные цифры.",
        "Движок 0.6.2, C++/CUDA, лицензия MIT: MSVC 19.44 + CUDA 13.0.48 на Windows, gcc 16 + CUDA 13.5 на Linux. Веса модели не входят.",
    ],
    perf_h="Измеренные результаты", perf_caption="Тайминги движка из basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 на тест. Строки Linux: второй хост, та же модель GPU, Xeon E5-2673 v3, 62 ГБ ОЗУ, CUDA 13.5.",
    req_h="Требования", req=[
        "Windows 10/11 x64 или Linux x64 и драйвер NVIDIA с поддержкой CUDA 13 (проверено на 616.92 и 620.73).",
        "Рантайм CUDA 13: DLL cublas64_13.dll и cublasLt64_13.dll плюс VC++ 2015-2022 x64 на Windows; libcudart.so.13, libcublas.so.13 и libcublasLt.so.13 на Linux (системный toolkit или pip-колёса, см. Linux-гайд).",
        "32 ГБ ОЗУ — проверенный минимум для Qwen4-35B-A3B Q4 в этом форке.",
    ],
    lim_h="Известные ограничения", lim=[
        "Префилл 32K может упереться в RAM-guard на 32 ГБ; 16K работает стабильно. Снизьте --ram-reserve-mib или включите --mmap-experts.",
        "На Xeon E5 v3 нет AVX-512: пул экспертов на CPU считает на AVX2 и медленнее эталона на 2x3060.",
        "Базовый пакет не включает MTP-драфтер; готовый MTP-пак есть на Hugging Face, а рецепт конвертации — в docs.",
    ],
    links_h="Ссылки", canon="Каноническая версия страницы — английская.",
),
"ja": dict(
    name="日本語", dir="ltr",
    title="RTX 3060 12GB 1枚で Basalt: Qwen4-35B-A3B 最大 84 tok/s",
    desc="RTX 3060 12GB と 32GB メモリ向け MIT ライセンスの Basalt フォーク。sm_86、Qwen4-35B-A3B Q4_K_M + MTP、最大 83.6 tok/s、実測値。",
    h1="Basalt 3060 12GB",
    lead="NVIDIA RTX 3060 12GB（Ampere、sm_86）1枚と 32GB メモリ向けの MIT フォークです。MTP（spec 2）で Windows 上 Qwen4-35B-A3B Q4_K_M を最大 83.6 tok/s（struct）/ 56.1 tok/s（conv）で実行し、SSD からの読み取りは 0% です。",
    what_h="概要", what=[
        "sm_86 対応は giocom/basalt-3060X2（ブランチ sm86-rtx3060、コミット 6b354c3）由来で、2x RTX 3060 + 125GB メモリで検証済みです。",
        "このフォークは Windows ネイティブの MSVC ビルド、1枚用設定、Qwen4 GGUF 変換、実測値を追加します。",
        "エンジン 0.6.2、CUDA 13.0.48、MSVC 19.44、C++/CUDA、MIT ライセンス。モデル重みは含みません。",
    ],
    perf_h="実測結果", perf_caption="basalt-bench のエンジン計測、--spec 0 / --spec 2 (MTP)、kv int8、各テスト n=1。",
    req_h="要件", req=[
        "Windows 10/11 x64 と CUDA 13 対応の NVIDIA ドライバ（検証: 616.92）。",
        "CUDA 13 ランタイム DLL（cublas64_13.dll、cublasLt64_13.dll）と VC++ 2015-2022 x64 ランタイム。",
        "32GB メモリが、このフォークで Qwen4-35B-A3B Q4 を動かす検証済みの最小構成です。",
    ],
    lim_h="既知の制限", lim=[
        "32GB 環境では 32K プリフィルが RAM ガードに掛かることがあります。16K は安定。--ram-reserve-mib を下げるか --mmap-experts を使います。",
        "Xeon E5 v3 は AVX-512 非対応のため、CPU の専門家プールは AVX2 で動作し 2x3060 の参考値より遅くなります。",
        "ベースパックには MTP ドラフタが含まれません。既成の MTP パックは Hugging Face にあり、変換手順は docs にあります。",
    ],
    links_h="リンク", canon="このページの正典は英語版です。",
),
"fr": dict(
    name="Français", dir="ltr",
    title="Basalt sur RTX 3060 12GB : Qwen4-35B-A3B jusqu'à 84 tok/s",
    desc="Fork MIT de Basalt pour une RTX 3060 12GB et 32GB de RAM sous Windows : sm_86, Qwen4-35B-A3B Q4_K_M + MTP, jusqu'à 83.6 tok/s, chiffres mesurés.",
    h1="Basalt 3060 12GB",
    lead="Fork MIT prêt à l'emploi du moteur Basalt pour une NVIDIA RTX 3060 12GB (Ampere, sm_86) avec 32GB de RAM. Avec MTP (spec 2) il atteint 83.6 tok/s (struct) / 56.1 tok/s (conv) sous Windows ; 0% lu depuis le SSD.",
    what_h="Présentation", what=[
        "Le port sm_86 vient de giocom/basalt-3060X2 (branche sm86-rtx3060, commit 6b354c3), validé là-bas sur 2x RTX 3060 + 125GB de RAM.",
        "Ce fork ajoute un script de build MSVC natif Windows, des configs mono-carte, un convertisseur GGUF Qwen4 et des chiffres mesurés.",
        "Moteur 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, licence MIT. Aucun poids de modèle n'est inclus.",
    ],
    perf_h="Résultats mesurés", perf_caption="Temps moteur via basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 par test.",
    req_h="Prérequis", req=[
        "Windows 10/11 x64 avec un pilote NVIDIA compatible CUDA 13 (testé : 616.92).",
        "DLL runtime CUDA 13 : cublas64_13.dll et cublasLt64_13.dll, plus le runtime VC++ 2015-2022 x64.",
        "32GB de RAM est le minimum testé pour Qwen4-35B-A3B Q4 avec ce fork.",
    ],
    lim_h="Limites connues", lim=[
        "Un prefill de 32K peut déclencher la protection RAM avec 32GB ; 16K est stable. Réduisez --ram-reserve-mib ou utilisez --mmap-experts.",
        "Pas d'AVX-512 sur Xeon E5 v3 : le pool d'experts CPU tourne en AVX2 et est plus lent que la référence 2x3060.",
        "Le pack de base n'inclut pas le drafter MTP ; le pack MTP prêt est sur Hugging Face et la recette de conversion est dans docs.",
    ],
    links_h="Liens", canon="La version canonique de cette page est l'anglaise.",
),
"de": dict(
    name="Deutsch", dir="ltr",
    title="Basalt auf RTX 3060 12GB: Qwen4-35B-A3B bis 84 tok/s",
    desc="MIT-Fork von Basalt für eine RTX 3060 12GB und 32GB RAM unter Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, bis 83.6 tok/s, gemessene Werte.",
    h1="Basalt 3060 12GB",
    lead="MIT-Fork der Basalt-Engine für eine NVIDIA RTX 3060 12GB (Ampere, sm_86) mit 32GB RAM. Mit MTP (spec 2) erreicht er bis zu 83.6 tok/s (struct) / 56.1 tok/s (conv) unter Windows; 0% vom SSD gelesen.",
    what_h="Was das ist", what=[
        "Der sm_86-Port stammt aus giocom/basalt-3060X2 (Branch sm86-rtx3060, Commit 6b354c3) und wurde dort auf 2x RTX 3060 + 125GB RAM geprüft.",
        "Dieser Fork ergänzt ein natives Windows-MSVC-Buildskript, Ein-Karten-Configs, einen Qwen4-GGUF-Konverter und Messwerte.",
        "Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT-Lizenz. Es werden keine Modellgewichte ausgeliefert.",
    ],
    perf_h="Gemessene Ergebnisse", perf_caption="Engine-Zeiten aus basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 je Test.",
    req_h="Voraussetzungen", req=[
        "Windows 10/11 x64 mit einem NVIDIA-Treiber für CUDA 13 (getestet: 616.92).",
        "CUDA-13-Runtime-DLLs cublas64_13.dll und cublasLt64_13.dll sowie die VC++-2015-2022-x64-Runtime.",
        "32GB RAM sind das getestete Minimum für Qwen4-35B-A3B Q4 mit diesem Fork.",
    ],
    lim_h="Bekannte Grenzen", lim=[
        "32K-Prefill kann bei 32GB den RAM-Guard auslösen; 16K ist stabil. --ram-reserve-mib senken oder --mmap-experts nutzen.",
        "Kein AVX-512 auf Xeon E5 v3: Der CPU-Expertenpool läuft mit AVX2 und ist langsamer als die 2x3060-Referenz.",
        "Das Basispaket enthält keinen MTP-Drafter; das fertige MTP-Paket gibt es auf Hugging Face, das Konvertierungsrezept steht in docs.",
    ],
    links_h="Links", canon="Die kanonische Fassung dieser Seite ist Englisch.",
),
"id": dict(
    name="Bahasa Indonesia", dir="ltr",
    title="Basalt di RTX 3060 12GB: Qwen4-35B-A3B hingga 84 tok/s",
    desc="Fork MIT Basalt untuk satu RTX 3060 12GB dan 32GB RAM di Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, hingga 83.6 tok/s, angka terukur.",
    h1="Basalt 3060 12GB",
    lead="Fork MIT Basalt untuk satu NVIDIA RTX 3060 12GB (Ampere, sm_86) dengan 32GB RAM. Dengan MTP (spec 2) mencapai 83.6 tok/s (struct) / 56.1 tok/s (conv) di Windows; 0% dibaca dari SSD.",
    what_h="Apa ini", what=[
        "Port sm_86 berasal dari giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), diuji di sana pada 2x RTX 3060 + 125GB RAM.",
        "Fork ini menambahkan skrip build MSVC native Windows, konfigurasi satu kartu, konverter GGUF Qwen4, dan angka terukur.",
        "Mesin 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, lisensi MIT. Bobot model tidak disertakan.",
    ],
    perf_h="Hasil terukur", perf_caption="Waktu mesin dari basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 per uji.",
    req_h="Kebutuhan", req=[
        "Windows 10/11 x64 dengan driver NVIDIA yang mendukung CUDA 13 (diuji: 616.92).",
        "DLL runtime CUDA 13: cublas64_13.dll dan cublasLt64_13.dll, plus runtime VC++ 2015-2022 x64.",
        "32GB RAM adalah minimum teruji untuk Qwen4-35B-A3B Q4 dengan fork ini.",
    ],
    lim_h="Batasan yang diketahui", lim=[
        "Prefill 32K dapat memicu pengaman RAM pada 32GB; 16K stabil. Turunkan --ram-reserve-mib atau pakai --mmap-experts.",
        "Xeon E5 v3 tidak punya AVX-512: kumpulan pakar CPU berjalan di AVX2 dan lebih lambat dari referensi 2x3060.",
        "Paket dasar tidak menyertakan drafter MTP; paket MTP siap pakai ada di Hugging Face dan resep konversinya ada di docs.",
    ],
    links_h="Tautan", canon="Versi kanonis halaman ini adalah bahasa Inggris.",
),
"bn": dict(
    name="বাংলা", dir="ltr",
    title="RTX 3060 12GB-তে Basalt: Qwen4-35B-A3B, 84 tok/s পর্যন্ত",
    desc="একটি RTX 3060 12GB ও 32GB RAM-এর জন্য MIT Basalt ফর্ক: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s পর্যন্ত, মাপা সংখ্যা।",
    h1="Basalt 3060 12GB",
    lead="একটি NVIDIA RTX 3060 12GB (Ampere, sm_86) ও 32GB RAM-এর জন্য MIT ফর্ক। MTP (spec 2) সহ Windows-এ 83.6 tok/s (struct) / 56.1 tok/s (conv) পর্যন্ত; 0% SSD থেকে পড়া হয়।",
    what_h="এটি কী", what=[
        "sm_86 পোর্টটি giocom/basalt-3060X2 (ব্রাঞ্চ sm86-rtx3060, কমিট 6b354c3) থেকে, যা 2x RTX 3060 + 125GB RAM-এ যাচাই করা হয়েছে।",
        "এই ফর্ক Windows MSVC বিল্ড স্ক্রিপ্ট, এক-কার্ড কনফিগ, Qwen4 GGUF কনভার্টার ও মাপা সংখ্যা যোগ করে।",
        "ইঞ্জিন 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT লাইসেন্স। মডেল ওয়েট অন্তর্ভুক্ত নয়।",
    ],
    perf_h="মাপা ফলাফল", perf_caption="basalt-bench ইঞ্জিন টাইমিং, --spec 0 / --spec 2 (MTP), kv int8, প্রতি টেস্টে n=1।",
    req_h="প্রয়োজনীয়তা", req=[
        "Windows 10/11 x64 এবং CUDA 13 সমর্থিত NVIDIA ড্রাইভার (পরীক্ষিত: 616.92)।",
        "CUDA 13 রানটাইম DLL: cublas64_13.dll ও cublasLt64_13.dll, সঙ্গে VC++ 2015-2022 x64 রানটাইম।",
        "এই ফর্কে Qwen4-35B-A3B Q4-এর জন্য 32GB RAM পরীক্ষিত ন্যূনতম।",
    ],
    lim_h="জানা সীমাবদ্ধতা", lim=[
        "32GB-এ 32K প্রিফিল ইঞ্জিনের RAM গার্ডে আটকাতে পারে; 16K স্থিতিশীল। --ram-reserve-mib কমান বা --mmap-experts ব্যবহার করুন।",
        "Xeon E5 v3-এ AVX-512 নেই: CPU এক্সপার্ট পুল AVX2-তে চলে এবং 2x3060 রেফারেন্সের চেয়ে ধীর।",
        "বেস প্যাকে MTP ড্রাফটার নেই; রেডিমেড MTP প্যাক Hugging Face-এ আছে এবং কনভার্সন রেসিপি docs-এ আছে।",
    ],
    links_h="লিংক", canon="এই পৃষ্ঠার প্রামাণ্য সংস্করণ ইংরেজি।",
),
"ur": dict(
    name="اردو", dir="rtl",
    title="RTX 3060 12GB پر Basalt: Qwen4-35B-A3B، 84 tok/s تک",
    desc="ایک RTX 3060 12GB اور 32GB RAM کے لیے MIT Basalt فورک: sm_86، Qwen4-35B-A3B Q4_K_M + MTP، 83.6 tok/s تک، ماپے گئے اعداد۔",
    h1="Basalt 3060 12GB",
    lead="ایک NVIDIA RTX 3060 12GB (Ampere، sm_86) اور 32GB RAM کے لیے MIT فورک۔ MTP (spec 2) کے ساتھ Windows پر 83.6 tok/s (struct) / 56.1 tok/s (conv) تک؛ 0% SSD سے پڑھا جاتا ہے۔",
    what_h="یہ کیا ہے", what=[
        "sm_86 پورٹ giocom/basalt-3060X2 (برانچ sm86-rtx3060، کمٹ 6b354c3) سے ہے، جہاں اسے 2x RTX 3060 + 125GB RAM پر جانچا گیا۔",
        "یہ فورک Windows MSVC بلڈ اسکرپٹ، سنگل کارڈ کنفگ، Qwen4 GGUF کنورٹر اور ماپے گئے اعداد شامل کرتا ہے۔",
        "انجن 0.6.2، CUDA 13.0.48، MSVC 19.44، C++/CUDA، MIT لائسنس۔ ماڈل ویٹ شامل نہیں۔",
    ],
    perf_h="ماپے گئے نتائج", perf_caption="basalt-bench انجن ٹائمنگ، --spec 0 / --spec 2 (MTP)، kv int8، فی ٹیسٹ n=1۔",
    req_h="تقاضے", req=[
        "Windows 10/11 x64 اور CUDA 13 کی حمایت کرنے والا NVIDIA ڈرائیور (جانچا گیا: 616.92)۔",
        "CUDA 13 رن ٹائم DLL: cublas64_13.dll اور cublasLt64_13.dll، نیز VC++ 2015-2022 x64 رن ٹائم۔",
        "اس فورک کے ساتھ Qwen4-35B-A3B Q4 کے لیے 32GB RAM جانچا گیا کم از کم ہے۔",
    ],
    lim_h="معلوم حدود", lim=[
        "32GB پر 32K پریفِل انجن کے RAM گارڈ سے ٹکرا سکتا ہے؛ 16K مستحکم ہے۔ --ram-reserve-mib کم کریں یا --mmap-experts دیں۔",
        "Xeon E5 v3 میں AVX-512 نہیں: CPU ماہر پول AVX2 پر چلتا ہے اور 2x3060 حوالے سے سست ہے۔",
        "بنیادی پیک میں MTP ڈرافٹر شامل نہیں؛ تیار MTP پیک Hugging Face پر ہے اور کنورژن ترکیب docs میں ہے۔",
    ],
    links_h="روابط", canon="اس صفحے کا مستند نسخہ انگریزی ہے۔",
),
"ko": dict(
    name="한국어", dir="ltr",
    title="RTX 3060 12GB 한 장으로 Basalt: Qwen4-35B-A3B 최대 84 tok/s",
    desc="RTX 3060 12GB와 32GB RAM을 위한 MIT Basalt 포크: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 최대 83.6 tok/s, 측정값。",
    h1="Basalt 3060 12GB",
    lead="NVIDIA RTX 3060 12GB(Ampere, sm_86) 한 장과 32GB RAM용 MIT 포크입니다. MTP(spec 2)로 Windows에서 최대 83.6 tok/s(struct) / 56.1 tok/s(conv)를 달성하며 SSD 읽기는 0%입니다。",
    what_h="무엇인가", what=[
        "sm_86 포팅은 giocom/basalt-3060X2(브랜치 sm86-rtx3060, 커밋 6b354c3)에서 왔고, 2x RTX 3060 + 125GB RAM에서 검증되었습니다.",
        "이 포크는 Windows 네이티브 MSVC 빌드 스크립트, 단일 카드 설정, Qwen4 GGUF 변환기, 측정값을 추가합니다.",
        "엔진 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT 라이선스. 모델 가중치는 포함되지 않습니다.",
    ],
    perf_h="측정 결과", perf_caption="basalt-bench 엔진 타이밍, --spec 0 / --spec 2 (MTP), kv int8, 테스트당 n=1.",
    req_h="요구 사항", req=[
        "Windows 10/11 x64와 CUDA 13을 지원하는 NVIDIA 드라이버(검증: 616.92).",
        "CUDA 13 런타임 DLL cublas64_13.dll, cublasLt64_13.dll 및 VC++ 2015-2022 x64 런타임.",
        "이 포크로 Qwen4-35B-A3B Q4를 돌리는 검증된 최소 메모리는 32GB입니다.",
    ],
    lim_h="알려진 한계", lim=[
        "32GB에서는 32K 프리필이 RAM 가드에 걸릴 수 있습니다. 16K는 안정적입니다. --ram-reserve-mib를 낮추거나 --mmap-experts를 쓰세요.",
        "Xeon E5 v3에는 AVX-512가 없어 CPU 전문가 풀이 AVX2로 돌며 2x3060 기준보다 느립니다.",
        "기본 팩에는 MTP 드래프터가 포함되지 않습니다. 완성된 MTP 팩은 Hugging Face에 있고 변환 방법은 docs에 있습니다.",
    ],
    links_h="링크", canon="이 페이지의 표준본은 영어입니다.",
),
"tr": dict(
    name="Türkçe", dir="ltr",
    title="Tek RTX 3060 12GB'de Basalt: Qwen4-35B-A3B 84 tok/s'ye kadar",
    desc="Tek RTX 3060 12GB ve 32GB RAM için MIT lisanslı Basalt çatalı: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s'ye kadar, ölçülen değerler.",
    h1="Basalt 3060 12GB",
    lead="Tek NVIDIA RTX 3060 12GB (Ampere, sm_86) ve 32GB RAM için MIT çatalı. MTP (spec 2) ile Windows'ta 83.6 tok/s (struct) / 56.1 tok/s (conv) değerine ulaşır; SSD'den okuma %0.",
    what_h="Nedir", what=[
        "sm_86 portu giocom/basalt-3060X2 (sm86-rtx3060 dalı, 6b354c3 commit'i) kaynaklıdır ve orada 2x RTX 3060 + 125GB RAM ile doğrulanmıştır.",
        "Bu çatal Windows MSVC derleme betiği, tek kart yapılandırmaları, Qwen4 GGUF dönüştürücüsü ve ölçülen değerleri ekler.",
        "Motor 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT lisansı. Model ağırlıkları paket içinde değildir.",
    ],
    perf_h="Ölçülen sonuçlar", perf_caption="basalt-bench motor zamanlamaları, --spec 0 / --spec 2 (MTP), kv int8, test başına n=1.",
    req_h="Gereksinimler", req=[
        "Windows 10/11 x64 ve CUDA 13 destekli NVIDIA sürücüsü (test: 616.92).",
        "CUDA 13 çalışma zamanı DLL'leri cublas64_13.dll ve cublasLt64_13.dll, ayrıca VC++ 2015-2022 x64 çalışma zamanı.",
        "Bu çatalla Qwen4-35B-A3B Q4 için test edilen en düşük RAM 32GB'dır.",
    ],
    lim_h="Bilinen sınırlar", lim=[
        "32GB'da 32K prefill motorun RAM korumasına takılabilir; 16K kararlı. --ram-reserve-mib değerini düşürün veya --mmap-experts kullanın.",
        "Xeon E5 v3'te AVX-512 yok: CPU uzman havuzu AVX2 ile çalışır ve 2x3060 referansından yavaştır.",
        "Temel pakette MTP drafter yok; hazır MTP paketi Hugging Face'te, dönüştürme tarifi docs'ta.",
    ],
    links_h="Bağlantılar", canon="Bu sayfanın kanonik sürümü İngilizcedir.",
),
"vi": dict(
    name="Tiếng Việt", dir="ltr",
    title="Basalt trên RTX 3060 12GB: Qwen4-35B-A3B lên đến 84 tok/s",
    desc="Bản fork MIT của Basalt cho một RTX 3060 12GB và 32GB RAM trên Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, lên đến 83.6 tok/s, số đo thực tế.",
    h1="Basalt 3060 12GB",
    lead="Bản fork MIT của engine Basalt cho một NVIDIA RTX 3060 12GB (Ampere, sm_86) với 32GB RAM. Với MTP (spec 2) đạt 83.6 tok/s (struct) / 56.1 tok/s (conv) trên Windows; 0% đọc từ SSD.",
    what_h="Đây là gì", what=[
        "Bản port sm_86 đến từ giocom/basalt-3060X2 (nhánh sm86-rtx3060, commit 6b354c3), đã kiểm chứng trên 2x RTX 3060 + 125GB RAM.",
        "Fork này bổ sung script build MSVC gốc Windows, cấu hình một card, bộ chuyển GGUF Qwen4 và số đo thực tế.",
        "Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, giấy phép MIT. Không kèm trọng số mô hình.",
    ],
    perf_h="Kết quả đo", perf_caption="Thời gian từ engine qua basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 mỗi bài.",
    req_h="Yêu cầu", req=[
        "Windows 10/11 x64 với driver NVIDIA hỗ trợ CUDA 13 (đã thử: 616.92).",
        "DLL runtime CUDA 13: cublas64_13.dll và cublasLt64_13.dll, cùng runtime VC++ 2015-2022 x64.",
        "32GB RAM là mức tối thiểu đã thử cho Qwen4-35B-A3B Q4 với fork này.",
    ],
    lim_h="Giới hạn đã biết", lim=[
        "Prefill 32K có thể chạm chốt RAM trên 32GB; 16K ổn định. Giảm --ram-reserve-mib hoặc dùng --mmap-experts.",
        "Xeon E5 v3 không có AVX-512: pool chuyên gia CPU chạy AVX2 và chậm hơn mốc 2x3060.",
        "Gói cơ bản không có MTP drafter; gói MTP sẵn có trên Hugging Face và công thức chuyển đổi nằm trong docs.",
    ],
    links_h="Liên kết", canon="Bản tiếng Anh là bản chuẩn của trang này.",
),
"mr": dict(
    name="मराठी", dir="ltr",
    title="RTX 3060 12GB वर Basalt: Qwen4-35B-A3B, 84 tok/s पर्यंत",
    desc="एका RTX 3060 12GB आणि 32GB RAM साठी MIT परवान्याचा Basalt फोर्क: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s पर्यंत, मोजलेले आकडे.",
    h1="Basalt 3060 12GB",
    lead="एका NVIDIA RTX 3060 12GB (Ampere, sm_86) आणि 32GB RAM साठी तयार MIT फोर्क. MTP (spec 2) सह Windows वर 83.6 tok/s (struct) / 56.1 tok/s (conv) पर्यंत; SSD वरून 0% वाचले जाते.",
    what_h="हे काय आहे", what=[
        "sm_86 पोर्ट giocom/basalt-3060X2 (शाखा sm86-rtx3060, कमिट 6b354c3) मधून आला आहे; तिथे तो 2x RTX 3060 + 125GB RAM वर तपासला गेला.",
        "हा फोर्क Windows साठी MSVC बिल्ड स्क्रिप्ट, सिंगल-कार्ड कॉन्फिग, Qwen4 GGUF कन्व्हर्टर आणि मोजलेले आकडे जोडतो.",
        "इंजिन 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT परवाना. मॉडेल वेट्स समाविष्ट नाहीत.",
    ],
    perf_h="मोजलेले निकाल", perf_caption="basalt-bench इंजिन टाइमिंग, --spec 0 / --spec 2 (MTP), kv int8, प्रति चाचणी n=1.",
    req_h="आवश्यकता", req=[
        "Windows 10/11 x64 आणि CUDA 13 ला समर्थन देणारा NVIDIA ड्रायव्हर (चाचणी: 616.92).",
        "CUDA 13 रनटाइम DLL cublas64_13.dll आणि cublasLt64_13.dll, तसेच VC++ 2015-2022 x64 रनटाइम.",
        "या फोर्कसह Qwen4-35B-A3B Q4 साठी 32GB RAM ही तपासलेली किमान आवश्यकता आहे.",
    ],
    lim_h="ज्ञात मर्यादा", lim=[
        "32GB वर 32K प्रीफिल इंजिनच्या RAM गार्डला भिडू शकते; 16K स्थिर आहे. --ram-reserve-mib कमी करा किंवा --mmap-experts वापरा.",
        "Xeon E5 v3 मध्ये AVX-512 नाही: CPU एक्सपर्ट पूल AVX2 वर चालतो आणि 2x3060 संदर्भापेक्षा हळू आहे.",
        "बेस पॅकमध्ये MTP ड्राफ्टर नाही; तयार MTP पॅक Hugging Face वर आहे आणि कन्व्हर्जन रेसिपी docs मध्ये आहे.",
    ],
    links_h="दुवे", canon="या पानाची अधिकृत आवृत्ती इंग्रजी आहे.",
),
"te": dict(
    name="తెలుగు", dir="ltr",
    title="RTX 3060 12GBపై Basalt: Qwen4-35B-A3B, 84 tok/s వరకు",
    desc="ఒక RTX 3060 12GB మరియు 32GB RAM కోసం MIT లైసెన్స్ ఉన్న Basalt ఫోర్క్: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s వరకు, కొలిచిన సంఖ్యలు.",
    h1="Basalt 3060 12GB",
    lead="ఒక NVIDIA RTX 3060 12GB (Ampere, sm_86) మరియు 32GB RAM కోసం సిద్ధంగా ఉన్న MIT ఫోర్క్. MTP (spec 2)తో Windowsపై 83.6 tok/s (struct) / 56.1 tok/s (conv) వరకు; SSD నుండి 0% చదవబడుతుంది.",
    what_h="ఇది ఏమిటి", what=[
        "sm_86 పోర్ట్ giocom/basalt-3060X2 (బ్రాంచ్ sm86-rtx3060, కమిట్ 6b354c3) నుండి వచ్చింది; అక్కడ 2x RTX 3060 + 125GB RAMపై పరీక్షించారు.",
        "ఈ ఫోర్క్ Windows కోసం MSVC బిల్డ్ స్క్రిప్ట్, సింగిల్-కార్డ్ కాన్ఫిగ్‌లు, Qwen4 GGUF కన్వర్టర్ మరియు కొలిచి��� సంఖ్యలను జోడిస్తుంది.",
        "ఇంజిన్ 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT లైసెన్స్. మోడల్ వెయిట్లు ఇందులో లేవు.",
    ],
    perf_h="కొలిచిన ఫలితాలు", perf_caption="basalt-bench ఇంజిన్ టైమింగ్‌లు, --spec 0 / --spec 2 (MTP), kv int8, ప్రతి పరీక్షకు n=1.",
    req_h="అవసరాలు", req=[
        "Windows 10/11 x64 మరియు CUDA 13కు మద్దతిచ్చే NVIDIA డ్రైవర్ (పరీక్షించినది: 616.92).",
        "CUDA 13 రన్‌టైమ్ DLLలు cublas64_13.dll మరియు cublasLt64_13.dll, దానితో VC++ 2015-2022 x64 రన్‌టైమ్.",
        "ఈ ఫోర్క్‌తో Qwen4-35B-A3B Q4 కోసం 32GB RAM పరీక్షించిన కనీస మొత్తం.",
    ],
    lim_h="తెలిసిన పరిమితులు", lim=[
        "32GBపై 32K ప్రీఫిల్ ఇంజిన్ RAM గార్డ్‌ను తాకవచ్చు; 16K స్థిరంగా ఉంది. --ram-reserve-mib తగ్గించండి లేదా --mmap-experts వాడండి.",
        "Xeon E5 v3లో AVX-512 లేదు: CPU ఎక్స్‌పర్ట్ పూల్ AVX2పై నడుస్తుంది, 2x3060 సూచన కంటే నెమ్మది.",
        "బేస్ ప్యాక్‌లో MTP డ్రాఫ్టర్ లేదు; సిద్ధమైన MTP ప్యాక్ Hugging Faceలో ఉంది, కన్వర్షన్ రెసిపీ docsలో ఉంది.",
    ],
    links_h="లింకులు", canon="ఈ పేజీ అధికారిక వెర్షన్ ఆంగ్లంలో ఉంది.",
),
"sw": dict(
    name="Kiswahili", dir="ltr",
    title="Basalt kwenye RTX 3060 12GB: Qwen4-35B-A3B hadi 84 tok/s",
    desc="Fork ya Basalt yenye leseni ya MIT kwa RTX 3060 12GB moja na 32GB RAM kwenye Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, hadi 83.6 tok/s, namba zilizopimwa.",
    h1="Basalt 3060 12GB",
    lead="Fork ya MIT tayari kutumika ya injini ya Basalt kwa NVIDIA RTX 3060 12GB moja (Ampere, sm_86) na 32GB RAM. Ukiwa na MTP (spec 2) hufikia 83.6 tok/s (struct) / 56.1 tok/s (conv) kwenye Windows; 0% husomwa kutoka SSD.",
    what_h="Hii ni nini", what=[
        "Porti ya sm_86 inatoka giocom/basalt-3060X2 (tawi sm86-rtx3060, commit 6b354c3), ilipojaribiwa kwenye 2x RTX 3060 + 125GB RAM.",
        "Fork hii inaongeza script ya kujenga MSVC kwa Windows, config za kadi moja, kibadilishi cha Qwen4 GGUF, na namba zilizopimwa.",
        "Injini 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, leseni ya MIT. Uzito wa modeli haujumuishwi.",
    ],
    perf_h="Matokeo yaliyopimwa", perf_caption="Muda wa injini kutoka basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 kwa kila jaribio.",
    req_h="Mahitaji", req=[
        "Windows 10/11 x64 na dereva wa NVIDIA unaotumia CUDA 13 (ulijaribiwa: 616.92).",
        "DLL za runtime za CUDA 13: cublas64_13.dll na cublasLt64_13.dll, pamoja na runtime ya VC++ 2015-2022 x64.",
        "32GB RAM ndiyo kiwango cha chini kilichojaribiwa kwa Qwen4-35B-A3B Q4 na fork hii.",
    ],
    lim_h="Mipaka inayojulikana", lim=[
        "Prefill ya 32K inaweza kugonga ulinzi wa RAM kwenye 32GB; 16K ni thabiti. Punguza --ram-reserve-mib au tumia --mmap-experts.",
        "Xeon E5 v3 haina AVX-512: bwawa la wataalam wa CPU linatumia AVX2 na ni polepole kuliko rejea ya 2x3060.",
        "Pakiti ya msingi haijumuishi drafter ya MTP; pakiti ya MTP iko Hugging Face, na mapishi ya ubadilishaji yako docs.",
    ],
    links_h="Viungo", canon="Toleo la Kiingereza ndilo toleo rasmi la ukurasa huu.",
),
"ha": dict(
    name="Hausa", dir="ltr",
    title="Basalt a kan RTX 3060 12GB: Qwen4-35B-A3B har zuwa 84 tok/s",
    desc="Basalt fork mai lasisin MIT don RTX 3060 12GB ɗaya da 32GB RAM a Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, har zuwa 83.6 tok/s, lambobin da aka auna.",
    h1="Basalt 3060 12GB",
    lead="Fork na MIT da ke shirye don amfani da injin Basalt don NVIDIA RTX 3060 12GB ɗaya (Ampere, sm_86) da 32GB RAM. Da MTP (spec 2) yana kaiwa 83.6 tok/s (struct) / 56.1 tok/s (conv) a Windows; 0% ana karantawa daga SSD.",
    what_h="Menene wannan", what=[
        "Port ɗin sm_86 ya fito daga giocom/basalt-3060X2 (reshe sm86-rtx3060, commit 6b354c3), inda aka gwada shi a kan 2x RTX 3060 + 125GB RAM.",
        "Wannan fork yana ƙara rubutun ginin MSVC na Windows, saitin kati ɗaya, mai canza Qwen4 GGUF, da lambobin da aka auna.",
        "Injin 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, lasisin MIT. Ba a haɗa nauyin model ɗin ba.",
    ],
    perf_h="Sakamakon da aka auna", perf_caption="Lokacin injin daga basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 ga kowane gwaji.",
    req_h="Abin da ake buƙata", req=[
        "Windows 10/11 x64 da direban NVIDIA da ke goyon bayan CUDA 13 (wanda aka gwada: 616.92).",
        "DLL ɗin runtime na CUDA 13: cublas64_13.dll da cublasLt64_13.dll, tare da runtime na VC++ 2015-2022 x64.",
        "32GB RAM shi ne mafi ƙaranci da aka gwada don Qwen4-35B-A3B Q4 da wannan fork.",
    ],
    lim_h="Iyakokin da aka sani", lim=[
        "Prefill na 32K na iya cin karo da kariyar RAM a kan 32GB; 16K ɗin ya tabbata. Rage --ram-reserve-mib ko yi amfani da --mmap-experts.",
        "Xeon E5 v3 ba shi da AVX-512: tafkin ƙwararrun CPU yana aiki da AVX2 kuma ya fi jinkiri fiye da kwatancen 2x3060.",
        "Babban fakitin ba ya haɗa da MTP drafter; fakitin MTP a shirye yana kan Hugging Face, kuma tsarin canza yana cikin docs.",
    ],
    links_h="Hanyoyi", canon="Turanci ne ainihin sigar wannan shafi.",
),
"pa": dict(
    name="ਪੰਜਾਬੀ", dir="ltr",
    title="RTX 3060 12GB 'ਤੇ Basalt: Qwen4-35B-A3B, 84 tok/s ਤੱਕ",
    desc="ਇੱਕ RTX 3060 12GB ਅਤੇ 32GB RAM ਲਈ MIT ਲਾਇਸੰਸ ਵਾਲਾ Basalt ਫੋਰਕ: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s ਤੱਕ, ਮਾਪੇ ਹੋਏ ਅੰਕੜੇ.",
    h1="Basalt 3060 12GB",
    lead="ਇੱਕ NVIDIA RTX 3060 12GB (Ampere, sm_86) ਅਤੇ 32GB RAM ਲਈ ਤਿਆਰ MIT ਫੋਰਕ। MTP (spec 2) ਨਾਲ Windows 'ਤੇ 83.6 tok/s (struct) / 56.1 tok/s (conv) ਤੱਕ; SSD ਤੋਂ 0% ਪੜ੍ਹਿਆ ਜਾਂਦਾ ਹੈ।",
    what_h="ਇਹ ਕੀ ਹੈ", what=[
        "sm_86 ਪੋਰਟ giocom/basalt-3060X2 (ਸ਼ਾਖਾ sm86-rtx3060, ਕਮਿਟ 6b354c3) ਤੋਂ ਆਇਆ ਹੈ; ਉੱਥੇ ਇਹ 2x RTX 3060 + 125GB RAM 'ਤੇ ਜਾਂਚਿਆ ਗਿਆ।",
        "ਇਹ ਫੋਰਕ Windows ਲਈ MSVC ਬਿਲਡ ਸਕ੍ਰਿਪਟ, ਸਿੰਗਲ-ਕਾਰਡ ਕੌਂਫਿਗ, Qwen4 GGUF ਕਨਵਰਟਰ ਅਤੇ ਮਾਪੇ ਹੋਏ ਅੰਕੜੇ ਜੋੜਦਾ ਹੈ।",
        "ਇੰਜਣ 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT ਲਾਇਸੰਸ। ਮਾਡਲ ਵੇਟ ਸ਼ਾਮਲ ਨਹੀਂ ਹਨ।",
    ],
    perf_h="ਮਾਪੇ ਨਤੀਜੇ", perf_caption="basalt-bench ਇੰਜਣ ਟਾਈਮਿੰਗ, --spec 0 / --spec 2 (MTP), kv int8, ਪ੍ਰਤੀ ਟੈਸਟ n=1.",
    req_h="ਲੋੜਾਂ", req=[
        "Windows 10/11 x64 ਅਤੇ CUDA 13 ਦਾ ਸਮਰਥਨ ਕਰਨ ਵਾਲਾ NVIDIA ਡਰਾਈਵਰ (ਟੈਸਟ: 616.92)।",
        "CUDA 13 ਰਨਟਾਈਮ DLL cublas64_13.dll ਅਤੇ cublasLt64_13.dll, ਨਾਲ VC++ 2015-2022 x64 ਰਨਟਾਈਮ।",
        "ਇਸ ਫੋਰਕ ਨਾਲ Qwen4-35B-A3B Q4 ਲਈ 32GB RAM ਟੈਸਟ ਕੀਤੀ ਘੱਟੋ-ਘੱਟ ਲੋੜ ਹੈ।",
    ],
    lim_h="ਜਾਣੀਆਂ ਸੀਮਾਵਾਂ", lim=[
        "32GB 'ਤੇ 32K ਪ੍ਰੀਫਿਲ ਇੰਜਣ ਦੇ RAM ਗਾਰਡ ਨਾਲ ਟਕਰਾ ਸਕਦਾ ਹੈ; 16K ਸਥਿਰ ਹੈ। --ram-reserve-mib ਘਟਾਓ ਜਾਂ --mmap-experts ਵਰਤੋ।",
        "Xeon E5 v3 ਵਿੱਚ AVX-512 ਨਹੀਂ: CPU ਐਕਸਪਰਟ ਪੂਲ AVX2 'ਤੇ ਚੱਲਦਾ ਹੈ ਅਤੇ 2x3060 ਹਵਾਲੇ ਨਾਲੋਂ ਹੌਲੀ ਹੈ।",
        "ਬੇਸ ਪੈਕ ਵਿੱਚ MTP ਡਰਾਫਟਰ ਨਹੀਂ; ਤਿਆਰ MTP ਪੈਕ Hugging Face 'ਤੇ ਹੈ ਅਤੇ ਕਨਵਰਜ਼ਨ ਰੈਸਿਪੀ docs ਵਿੱਚ ਹੈ।",
    ],
    links_h="ਲਿੰਕ", canon="ਇਸ ਪੰਨੇ ਦਾ ਅਧਿਕਾਰਤ ਸੰਸਕਰਣ ਅੰਗਰੇਜ਼ੀ ਹੈ।",
),
"tl": dict(
    name="Tagalog", dir="ltr",
    title="Basalt sa RTX 3060 12GB: Qwen4-35B-A3B hanggang 84 tok/s",
    desc="MIT fork ng Basalt para sa isang RTX 3060 12GB at 32GB RAM sa Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, hanggang 83.6 tok/s, mga numerong sinukat.",
    h1="Basalt 3060 12GB",
    lead="Isang handa-na-gamitin na MIT fork ng Basalt engine para sa isang NVIDIA RTX 3060 12GB (Ampere, sm_86) na may 32GB RAM. Sa MTP (spec 2) umaabot ito sa 83.6 tok/s (struct) / 56.1 tok/s (conv) sa Windows; 0% ang binabasa mula sa SSD.",
    what_h="Ano ito", what=[
        "Ang sm_86 port ay galing sa giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), kung saan sinubukan ito sa 2x RTX 3060 + 125GB RAM.",
        "Nagdadagdag ang fork na ito ng MSVC build script para sa Windows, mga config na isang card, Qwen4 GGUF converter, at mga numerong sinukat.",
        "Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT license. Walang kasamang model weights.",
    ],
    perf_h="Sinukat na resulta", perf_caption="Mga timing ng engine mula sa basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 bawat test.",
    req_h="Mga kinakailangan", req=[
        "Windows 10/11 x64 at NVIDIA driver na sumusuporta sa CUDA 13 (sinubukan: 616.92).",
        "CUDA 13 runtime DLLs na cublas64_13.dll at cublasLt64_13.dll, kasama ang VC++ 2015-2022 x64 runtime.",
        "Ang 32GB RAM ang sinubukang pinakamababa para sa Qwen4-35B-A3B Q4 kasama ang fork na ito.",
    ],
    lim_h="Mga kilalang limitasyon", lim=[
        "Ang 32K prefill ay maaaring tumama sa RAM guard sa 32GB; 16K ay stable. Bawasan ang --ram-reserve-mib o gamitin ang --mmap-experts.",
        "Walang AVX-512 sa Xeon E5 v3: ang CPU expert pool ay tumatakbo sa AVX2 at mas mabagal kaysa sa 2x3060 reference.",
        "Walang MTP drafter sa base pack; ang ready-made MTP pack ay nasa Hugging Face, at ang conversion recipe ay nasa docs.",
    ],
    links_h="Mga link", canon="Ang Ingles ang opisyal na bersyon ng pahinang ito.",
),
"ta": dict(
    name="தமிழ்", dir="ltr",
    title="RTX 3060 12GB-இல் Basalt: Qwen4-35B-A3B, 84 tok/s வரை",
    desc="ஒரு RTX 3060 12GB மற்றும் 32GB RAM-க்கான MIT உரிம Basalt ஃபோர்க்: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, 83.6 tok/s வரை, அளவிடப்பட்ட எண்கள்.",
    h1="Basalt 3060 12GB",
    lead="ஒரு NVIDIA RTX 3060 12GB (Ampere, sm_86) மற்றும் 32GB RAM-க்கான தயார் MIT ஃபோர்க். MTP (spec 2) உடன் Windows-இல் 83.6 tok/s (struct) / 56.1 tok/s (conv) வரை; SSD-இல் இருந்து 0% படிக்கப்படுகிறது.",
    what_h="இது என்ன", what=[
        "sm_86 போர்ட் giocom/basalt-3060X2 (கிளை sm86-rtx3060, கமிட் 6b354c3) இல் இருந்து வந்தது; அங்கு 2x RTX 3060 + 125GB RAM-இல் சோதிக்கப்பட்டது.",
        "இந்த ஃபோர்க் Windows-க்கான MSVC கட்டுமான ஸ்கிரிப்ட், ஒற்றை-கார்டு கட்டமைப்புகள், Qwen4 GGUF மாற்றி மற்றும் அளவிடப்பட்ட எண்களைச் சேர்க்கிறது.",
        "இன்ஜின் 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT உரிமம். மாடல் எடைகள் இல்லை.",
    ],
    perf_h="அளவிடப்பட்ட முடிவுகள்", perf_caption="basalt-bench இன்ஜின் நேரங்கள், --spec 0 / --spec 2 (MTP), kv int8, ஒரு சோதனைக்கு n=1.",
    req_h="தேவைகள்", req=[
        "Windows 10/11 x64 மற்றும் CUDA 13-ஐ ஆதரிக்கும் NVIDIA இயக்கி (சோதித்தது: 616.92).",
        "CUDA 13 இயக்க நேர DLL-கள் cublas64_13.dll மற்றும் cublasLt64_13.dll, உடன் VC++ 2015-2022 x64 இயக்க நேரம்.",
        "இந்த ஃபோர்க்குடன் Qwen4-35B-A3B Q4-க்கு 32GB RAM சோதிக்கப்பட்ட குறைந்தபட்சம்.",
    ],
    lim_h="அறியப்பட்ட வரம்புகள்", lim=[
        "32GB-இல் 32K ப்ரீஃபில் இன்ஜின் RAM காவலுடன் மோதலாம்; 16K நிலையானது. --ram-reserve-mib குறைக்கவும் அல்லது --mmap-experts பயன்படுத்தவும்.",
        "Xeon E5 v3-இல் AVX-512 இல்லை: CPU நிபுணர் குளம் AVX2-இல் இயங்குகிறது, 2x3060 குறிப்பை விட மெதுவானது.",
        "அடிப்படை பேக்கில் MTP டிராஃப்டர் இல்லை; தயார் MTP பேக் Hugging Face-இல் உள்ளது, மாற்ற செய்முறை docs-இல் உள்ளது.",
    ],
    links_h="இணைப்புகள்", canon="இந்தப் பக்கத்தின் அதிகாரப்பூர்வ பதிப்பு ஆங்கிலம்.",
),
"fa": dict(
    name="فارسی", dir="rtl",
    title="Basalt روی RTX 3060 12GB: Qwen4-35B-A3B تا 84 tok/s",
    desc="انشعاب MIT از Basalt برای یک RTX 3060 12GB و 32GB حافظه روی Windows: sm_86، Qwen4-35B-A3B Q4_K_M + MTP، تا 83.6 tok/s، اعداد اندازه‌گیری‌شده.",
    h1="Basalt 3060 12GB",
    lead="انشعاب MIT آماده برای موتور Basalt روی یک NVIDIA RTX 3060 12GB (Ampere، sm_86) با 32GB حافظه. با MTP (spec 2) روی Windows تا 83.6 tok/s (struct) / 56.1 tok/s (conv) می‌رسد؛ 0% از SSD خوانده می‌شود.",
    what_h="این چیست", what=[
        "پورت sm_86 از giocom/basalt-3060X2 (شاخه sm86-rtx3060، کامیت 6b354c3) می‌آید، جایی که روی 2x RTX 3060 + 125GB حافظه آزمایش شده است.",
        "این انشعاب اسکریپت ساخت MSVC برای Windows، پیکربندی‌های یک‌کارتی، مبدل Qwen4 GGUF و اعداد اندازه‌گیری‌شده را اضافه می‌کند.",
        "موتور 0.6.2، CUDA 13.0.48، MSVC 19.44، C++/CUDA، پروانه MIT. وزن‌های مدل ارائه نمی‌شود.",
    ],
    perf_h="نتایج اندازه‌گیری‌شده", perf_caption="زمان‌های موتور از basalt-bench، ‏--spec 0 / --spec 2 (MTP)، ‏kv int8، ‏n=1 برای هر آزمون.",
    req_h="نیازمندی‌ها", req=[
        "Windows 10/11 x64 و درایور NVIDIA با پشتیبانی CUDA 13 (آزمایش‌شده: 616.92).",
        "کتابخانه‌های زمان اجرای CUDA 13: cublas64_13.dll و cublasLt64_13.dll، همراه با زمان اجرای VC++ 2015-2022 x64.",
        "32GB حافظه کمینهٔ آزمایش‌شده برای Qwen4-35B-A3B Q4 با این انشعاب است.",
    ],
    lim_h="محدودیت‌های شناخته‌شده", lim=[
        "پیش‌پرکردن 32K روی 32GB ممکن است به محافظ حافظهٔ موتور برخورد کند؛ 16K پایدار است. --ram-reserve-mib را کم کنید یا از --mmap-experts استفاده کنید.",
        "Xeon E5 v3 فاقد AVX-512 است: استخر متخصص‌های CPU روی AVX2 اجرا می‌شود و از مرجع 2x3060 کندتر است.",
        "بستهٔ پایه دربردارندهٔ درفت‌کنندهٔ MTP نیست؛ بستهٔ آمادهٔ MTP روی Hugging Face است و دستور تبدیل در docs آمده است.",
    ],
    links_h="پیوندها", canon="نسخهٔ مرجع این صفحه انگلیسی است.",
),
"pcm": dict(
    name="Naijá", dir="ltr",
    title="Basalt on RTX 3060 12GB: Qwen4-35B-A3B up to 84 tok/s",
    desc="MIT fork of Basalt for one RTX 3060 12GB and 32GB RAM on Windows: sm_86, Qwen4-35B-A3B Q4_K_M + MTP, up to 83.6 tok/s, numbers we measure.",
    h1="Basalt 3060 12GB",
    lead="One ready-to-use MIT fork of Basalt engine for one NVIDIA RTX 3060 12GB (Ampere, sm_86) wit 32GB RAM. Wit MTP (spec 2) e de run 83.6 tok/s (struct) / 56.1 tok/s (conv) on Windows; 0% de come from SSD.",
    what_h="Wetin dis be", what=[
        "Di sm_86 port come from giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3), wey dem test am for 2x RTX 3060 + 125GB RAM.",
        "Dis fork add MSVC build script for Windows, one-card configs, Qwen4 GGUF converter, and di numbers we measure.",
        "Engine 0.6.2, CUDA 13.0.48, MSVC 19.44, C++/CUDA, MIT license. No model weights dey inside.",
    ],
    perf_h="Result we measure", perf_caption="Engine timing from basalt-bench, --spec 0 / --spec 2 (MTP), kv int8, n=1 per test.",
    req_h="Wetin you need", req=[
        "Windows 10/11 x64 and NVIDIA driver wey support CUDA 13 (we test: 616.92).",
        "CUDA 13 runtime DLL cublas64_13.dll and cublasLt64_13.dll, plus VC++ 2015-2022 x64 runtime.",
        "32GB RAM na di minimum we test for Qwen4-35B-A3B Q4 wit dis fork.",
    ],
    lim_h="Known limit", lim=[
        "32K prefill fit hit di engine RAM guard for 32GB; 16K stable. Reduce --ram-reserve-mib or use --mmap-experts.",
        "Xeon E5 v3 no get AVX-512: di CPU expert pool de run AVX2 and e slower pass di 2x3060 reference.",
        "Di base pack no get MTP drafter; di ready MTP pack dey Hugging Face, and di conversion recipe dey docs.",
    ],
    links_h="Links", canon="English na di correct version of dis page.",
),
}

ORDER = ["en", "zh-Hans", "hi", "es", "ar", "pt", "ru", "ja", "fr", "de", "id", "bn", "ur", "ko", "tr", "vi",
         "mr", "te", "sw", "ha", "pa", "tl", "ta", "fa", "pcm"]

STAT_VRAM = {
    "en": "experts in VRAM", "zh-Hans": "专家在 VRAM", "hi": "एक्सपर्ट VRAM में",
    "es": "expertos en VRAM", "ar": "خبراء في VRAM", "pt": "especialistas na VRAM",
    "ru": "экспертов в VRAM", "ja": "専門家が VRAM に", "fr": "experts en VRAM",
    "de": "Experten in VRAM", "id": "pakar di VRAM", "bn": "এক্সপার্ট VRAM-এ",
    "ur": "ماہرین VRAM میں", "ko": "전문가 VRAM", "tr": "uzman VRAM'de",
    "vi": "chuyên gia trong VRAM",
    "mr": "VRAM मधील एक्सपर्ट",
    "te": "VRAMలో నిపుణులు",
    "sw": "wataalam katika VRAM",
    "ha": "ƙwararru a VRAM",
    "pa": "VRAM ਵਿੱਚ ਮਾਹਰ",
    "tl": "mga eksperto sa VRAM",
    "ta": "VRAM-இல் நிபுணர்கள்",
    "fa": "متخصص‌ها در VRAM",
    "pcm": "experts for VRAM"
}

QUICK_H = {
    "en": "Quick start", "zh-Hans": "快速开始", "hi": "त्वरित शुरुआत",
    "es": "Inicio rápido", "ar": "بدء سريع", "pt": "Início rápido",
    "ru": "Быстрый старт", "ja": "クイックスタート", "fr": "Démarrage rapide",
    "de": "Schnellstart", "id": "Mulai cepat", "bn": "দ্রুত শুরু",
    "ur": "فوری آغاز", "ko": "빠른 시작", "tr": "Hızlı başlangıç",
    "vi": "Bắt đầu nhanh",
    "mr": "द्रुत प्रारंभ",
    "te": "త్వరిత ప్రారంభం",
    "sw": "Anza haraka",
    "ha": "Farawa da sauri",
    "pa": "ਤੇਜ਼ ਸ਼ੁਰੂਆਤ",
    "tl": "Mabilis na simula",
    "ta": "விரைவு தொடக்கம்",
    "fa": "شروع سریع",
    "pcm": "Quick start"
}

CSS = """\
:root{--bg:#0a0c10;--bg2:#0f1319;--fg:#e9edf2;--mut:#98a3b3;--line:#232a36;--acc:#7cc4ff;--acc2:#9dffb0;--card:#11161e;--card2:#151b24;--warn:#ffd27c}
@media (prefers-color-scheme:light){:root{--bg:#f7f9fc;--bg2:#eef3f9;--fg:#11161d;--mut:#596474;--line:#dde4ee;--acc:#0a5fb4;--acc2:#0a7a3d;--card:#fff;--card2:#f4f7fb;--warn:#8a5a00}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",Arial,sans-serif}
body::before{content:"";position:fixed;inset:0 0 auto 0;height:420px;background:radial-gradient(60% 100% at 50% 0,color-mix(in srgb,var(--acc) 16%,transparent),transparent 70%);pointer-events:none;z-index:-1}
a{color:var(--acc)}
a:hover{text-decoration-thickness:2px}
.skip{position:absolute;left:-9999px}
.skip:focus{left:1rem;top:1rem;background:var(--acc);color:#000;padding:.5rem .8rem;border-radius:8px;z-index:9}
.wrap{max-width:66rem;margin:0 auto;padding:0 1.2rem}
header{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.head{display:flex;flex-wrap:wrap;gap:.5rem 1.2rem;align-items:center;justify-content:space-between;padding:.7rem 0}
.brand{font-weight:750;text-decoration:none;color:var(--fg);letter-spacing:-.01em;font-size:1.05rem}
.brand span{color:var(--acc)}
nav ul{list-style:none;display:flex;flex-wrap:wrap;gap:.15rem;margin:0;padding:0}
nav a{color:var(--mut);text-decoration:none;font-size:.82rem;padding:.22rem .42rem;border-radius:6px;white-space:nowrap}
nav a:hover,nav a:focus{color:var(--fg);background:var(--card2)}
nav a[aria-current=page]{color:var(--acc);background:var(--card2);box-shadow:inset 0 0 0 1px var(--line)}
main{padding:2.4rem 0 1rem}
.hero{padding:1.4rem 0 1rem;max-width:52rem}
.eyebrow{display:inline-flex;gap:.5rem;align-items:center;font:600 .76rem/1 ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);background:var(--card2);border:1px solid var(--line);border-radius:999px;padding:.42rem .8rem;margin-bottom:1rem}
h1{font-size:clamp(2rem,5vw,3.2rem);line-height:1.06;letter-spacing:-.025em;margin:0 0 .7rem}
h1 em{font-style:normal;background:linear-gradient(92deg,var(--acc),var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{font-size:1.12rem;color:var(--fg);max-width:44rem;margin:0 0 1.3rem}
.cta{display:flex;flex-wrap:wrap;gap:.55rem;margin:0 0 1.9rem}
.btn{display:inline-flex;align-items:center;gap:.45rem;text-decoration:none;font-weight:600;font-size:.92rem;padding:.62rem 1rem;border-radius:10px;border:1px solid var(--line);color:var(--fg);background:var(--card2);transition:transform .12s ease,border-color .12s ease}
.btn:hover{transform:translateY(-1px);border-color:var(--acc)}
.btn.primary{background:linear-gradient(180deg,var(--acc),color-mix(in srgb,var(--acc) 72%,#000));color:#04121d;border-color:transparent}
.btn.ghost{background:transparent}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(9.5rem,1fr));gap:.7rem;margin:0 0 2.4rem;padding:0;list-style:none}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:.85rem .95rem}
.stat b{display:block;font-size:1.65rem;line-height:1.1;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.stat small{display:block;color:var(--mut);font-size:.76rem;margin-top:.25rem;line-height:1.3}
section{padding:1.4rem 0;border-top:1px solid var(--line)}
h2{font-size:1.05rem;letter-spacing:.02em;text-transform:uppercase;color:var(--mut);margin:0 0 .9rem;font-weight:700}
h2::before{content:"";display:inline-block;width:.5rem;height:.5rem;border-radius:2px;background:var(--acc);margin-right:.55rem;vertical-align:middle}
ul{padding-left:1.15rem}
li{margin:.4rem 0}
.cards{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.7rem;margin:0}
.cards li{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:.85rem 1rem;font-size:.95rem}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:var(--card)}
table{border-collapse:collapse;width:100%;min-width:30rem;margin:0}
caption{text-align:left;color:var(--mut);font-size:.85rem;padding:.75rem .9rem .1rem}
th,td{text-align:left;padding:.6rem .9rem;border-bottom:1px solid var(--line)}
tbody tr:last-child td{border-bottom:0}
thead th{font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}
td:nth-child(2),th:nth-child(2){text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
td:nth-child(3),th:nth-child(3){text-align:right;color:var(--mut);font-size:.88rem}
pre{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1rem 1.1rem;overflow-x:auto;margin:0}
pre code{background:none;padding:0;font-size:.86rem;line-height:1.7;color:var(--fg)}
code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.9em;background:var(--card2);padding:.12rem .34rem;border-radius:5px}
.callout{background:color-mix(in srgb,var(--warn) 9%,var(--card));border:1px solid color-mix(in srgb,var(--warn) 32%,var(--line));border-radius:14px;padding:.2rem 1rem .9rem;margin:0}
.callout li{margin:.45rem 0}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:.7rem .95rem;margin:.5rem 0}
details summary{cursor:pointer;font-weight:600}
details p{color:var(--mut);margin:.6rem 0 .1rem}
.links{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(16rem,1fr));gap:.6rem;margin:0}
.links li{margin:0}
.links a{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:.8rem .95rem;text-decoration:none;font-size:.92rem;transition:border-color .12s ease,transform .12s ease}
.links a:hover{border-color:var(--acc);transform:translateY(-1px)}
.langs{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.4rem;margin:0}
.langs a{display:inline-block;font-size:.86rem;text-decoration:none;color:var(--fg);background:var(--card2);border:1px solid var(--line);border-radius:999px;padding:.3rem .72rem}
.langs a:hover{border-color:var(--acc)}
figure.bench{margin:1.6rem 0 .2rem;max-width:340px}
figure.bench img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:14px}
figure.bench figcaption{color:var(--mut);font-size:.86rem;margin-top:.5rem}
footer{border-top:1px solid var(--line);margin-top:1.6rem;padding:1.4rem 0 2.4rem;color:var(--mut);font-size:.88rem}
footer p{margin:.3rem 0}
@media (max-width:640px){main{padding-top:1.4rem}.stats{grid-template-columns:repeat(2,1fr)}.cta .btn{flex:1 1 auto;justify-content:center}}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
"""


def e(s):
    return html.escape(s, quote=True)


def page(code):
    d = LANG[code]
    is_en = code == "en"
    rel = "" if is_en else "../"
    url = BASE + "/" + ("" if is_en else code + "/")
    title, desc = d["title"], d["desc"]

    alts = "\n".join(
        '  <link rel="alternate" hreflang="%s" href="%s/">' % (c, BASE)
        if c == "en" else
        '  <link rel="alternate" hreflang="%s" href="%s/%s/">' % (c, BASE, c)
        for c in ORDER
    )
    alts += '\n  <link rel="alternate" hreflang="x-default" href="%s/">' % BASE

    switcher = "".join(
        '<li><a href="%s"%s>%s</a></li>' % (
            ("/" if c == "en" else "/%s/" % c) if is_en else (("../" if c == "en" else "../%s/" % c) if c != code else "./"),
            ' aria-current="page"' if c == code else "",
            e(LANG[c]["name"]),
        )
        for c in ORDER
    )

    rows = "\n".join(
        "      <tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(a), e(b), e(c)) for a, b, c in ROWS
    )

    def ul(items):
        return "\n".join("    <li>%s</li>" % e(x) for x in items)

    links = [
        ('Hugging Face: ready .basalt model pack (33.65 GB)', 'https://huggingface.co/ildargiv/Qwen4-35B-A3B-Basalt-sm86-3060-12gb'),
        ('GitHub: ildargiv/basalt-3060-12gb', REPO),
        ('Windows x64 release v0.6.2-sm86-win64-r2', RELEASE),
        ('Linux x64 release v0.6.2-sm86-linux64', LINUX_RELEASE),
        ('Benchmark flight log (raw data)', BENCH_LOG),
        ('Build guide: docs/3060-12gb-windows.md', REPO + '/blob/main/docs/3060-12gb-windows.md'),
        ('Linux build guide: docs/3060-12gb-linux.md', REPO + '/blob/main/docs/3060-12gb-linux.md'),
        ('Benchmarks: BENCHMARKS.md', REPO + '/blob/main/BENCHMARKS.md'),
        ('llms.txt for AI agents', BASE + '/llms.txt'),
    ]
    links_html = "\n".join('    <li><a href="%s">%s</a></li>' % (e(u), e(t)) for t, u in links)

    langs_html = "\n".join(
        '      <li><a href="%s"%s>%s</a></li>' % (
            ("/" if c == "en" else "/%s/" % c) if is_en else (("../" if c == "en" else "../%s/" % c) if c != code else "./"),
            ' aria-current="page"' if c == code else "",
            e(LANG[c]["name"]),
        )
        for c in ORDER
    )

    faq_html = ""
    if is_en:
        qa = "\n".join(
            "    <details><summary>%s</summary><p>%s</p></details>" % (e(q), e(a)) for q, a in d["faq"]
        )
        faq_html = """
  <section id="faq">
    <h2>%s</h2>
%s
  </section>""" % (e(d["faq_h"]), qa)

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": BASE + "/#website",
                "url": BASE + "/",
                "name": "Basalt 3060 12GB",
                "inLanguage": code,
                "description": LANG["en"]["desc"],
            },
            {
                "@type": "SoftwareSourceCode",
                "@id": BASE + "/#software",
                "name": "Basalt 3060 12GB",
                "description": LANG["en"]["desc"],
                "codeRepository": REPO,
                "programmingLanguage": ["C++", "CUDA"],
                "runtimePlatform": "Windows x64, CUDA 13",
                "version": "0.6.2",
                "license": "https://opensource.org/licenses/MIT",
                "author": {"@type": "Person", "name": "Ildar Gaisin", "url": "https://github.com/ildargiv"},
                "isBasedOn": "https://github.com/giocom/basalt-3060X2",
                "dateModified": DATE,
            },
            {
                "@type": "Dataset",
                "@id": BASE + "/#benchmarks",
                "name": "Basalt 3060 12GB benchmark results",
                "description": "Engine timings for Qwen4-35B-A3B Q4_K_M on one RTX 3060 12GB with 32GB RAM.",
                "creator": {"@type": "Person", "name": "Ildar Gaisin", "url": "https://github.com/ildargiv"},
                "license": "https://opensource.org/licenses/MIT",
                "datePublished": PUBLISHED,
                "isAccessibleForFree": True,
                "variableMeasured": ["decode tok/s", "prefill tok/s"],
                "url": BENCH_LOG,
            },
        ],
    }
    if is_en:
        jsonld["@graph"].append({
            "@type": "FAQPage",
            "@id": BASE + "/#faq",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in d["faq"]
            ],
        })

    return """<!doctype html>
<html lang="%(code)s" dir="%(dir)s">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s">
  <link rel="canonical" href="%(url)s">
  <meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">
  <meta name="author" content="ildargiv">
  <meta name="theme-color" content="#0b0d10">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Basalt 3060 12GB">
  <meta property="og:title" content="%(title)s">
  <meta property="og:description" content="%(desc)s">
  <meta property="og:url" content="%(url)s">
  <meta property="og:locale" content="%(locale)s">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="%(title)s">
  <meta name="twitter:description" content="%(desc)s">
%(alts)s
  <link rel="stylesheet" href="%(rel)sassets/style.css">
  <script type="application/ld+json">%(jsonld)s</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header>
  <div class="wrap head">
    <a class="brand" href="%(home)s">Basalt <span>3060 12GB</span></a>
    <nav aria-label="Language">
      <ul>%(switcher)s</ul>
    </nav>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <div class="hero">
      <p class="eyebrow">MIT &middot; Basalt 0.6.2 &middot; sm_86 &middot; Windows</p>
      <h1>%(h1)s</h1>
      <p class="lead">%(lead)s</p>
      <p class="cta">
        <a class="btn primary" href="%(repo)s">GitHub</a>
        <a class="btn" href="%(release)s">Release v0.6.2-r2</a>
        <a class="btn ghost" href="%(docs)s">Docs</a>
      </p>
      <ul class="stats">
        <li class="stat"><b>84</b><small>struct &middot; tok/s (MTP)</small></li>
        <li class="stat"><b>56</b><small>conv &middot; tok/s (MTP)</small></li>
        <li class="stat"><b>2,183</b><small>prefill 16K &middot; tok/s</small></li>
        <li class="stat"><b>0%%</b><small>SSD &middot; decode</small></li>
      </ul>

      <figure class="bench">
        <img src="%(rel)sassets/rtx3060-12gb.jpg" alt="ASUS GeForce RTX 3060 12 GB" width="1050" height="1400" loading="lazy">
        <figcaption>%(bench)s</figcaption>
      </figure>
    </div>

    <section id="what">
      <h2>%(what_h)s</h2>
      <ul class="cards">
%(what)s
      </ul>
    </section>

    <section id="numbers">
      <h2>%(perf_h)s</h2>
      <div class="tablewrap">
        <table>
          <caption>%(perf_caption)s</caption>
          <thead><tr><th scope="col">test</th><th scope="col">tok/s</th><th scope="col">note</th></tr></thead>
          <tbody>
%(rows)s
          </tbody>
        </table>
      </div>
    </section>

    <section id="quick">
      <h2>%(quick_h)s</h2>
      <pre><code>scripts\\build-windows.ps1
scripts\\convert-qwen4.ps1 -Gguf Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf -Out models\\Qwen4-35B-A3B-UD-Q4_K_M.basalt
bin\\basalt.exe serve --config configs\\one-3060-32gb.json
bin\\basalt-bench.exe --model models\\Qwen4-35B-A3B-UD-Q4_K_M.basalt -t conv,struct,prose --spec 0 --kv int8</code></pre>
    </section>

    <section id="requirements">
      <h2>%(req_h)s</h2>
      <ul>
%(req)s
      </ul>
    </section>

    <section id="limits">
      <h2>%(lim_h)s</h2>
      <ul class="callout">
%(lim)s
      </ul>
    </section>%(faq)s

    <section id="links">
      <h2>%(links_h)s</h2>
      <ul class="links">
%(links)s
      </ul>
    </section>

    <section id="languages">
      <h2>Languages</h2>
      <ul class="langs">
%(langs)s
      </ul>
    </section>
  </div>
</main>
<footer>
  <div class="wrap">
    <p>%(canon)s</p>
    <p>MIT &middot; %(date)s &middot; <a href="%(repo)s">github.com/ildargiv/basalt-3060-12gb</a></p>
  </div>
</footer>
</body>
</html>
""" % dict(
        code=code, dir=d["dir"], title=e(title), desc=e(desc), url=e(url), locale=OG[code],
        alts=alts, rel=rel, jsonld=json.dumps(jsonld, ensure_ascii=False, separators=(",", ":")),
        home="/" if is_en else "../", switcher=switcher, h1=e(d["h1"]), lead=e(d["lead"]),
        what_h=e(d["what_h"]), what=ul(d["what"]), perf_h=e(d["perf_h"]),
        perf_caption=e(d["perf_caption"]), rows=rows, req_h=e(d["req_h"]), req=ul(d["req"]),
        lim_h=e(d["lim_h"]), lim=ul(d["lim"]), faq=faq_html, links_h=e(d["links_h"]),
        links=links_html, canon=e(d["canon"]), repo=e(REPO), release=e(RELEASE),
        docs=e(REPO + "/blob/main/docs/3060-12gb-windows.md"),
        stat_vram=e(STAT_VRAM[code]), quick_h=e(QUICK_H[code]), langs=langs_html,
        bench=e(BENCH[code]), date=DATE,
    )


def md(code):
    d = LANG[code]
    rows = "\n".join("| %s | %s | %s |" % (a, b, c) for a, b, c in ROWS)
    return """# %(h1)s

> %(lead)s

**%(perf_h)s** — %(perf_caption)s

| test | tok/s | note |
| --- | ---: | --- |
%(rows)s

## %(what_h)s

%(what)s

## %(req_h)s

%(req)s

## %(lim_h)s

%(lim)s

## %(links_h)s

- [GitHub](%(repo)s)
- [Windows x64 release](%(release)s)
- [Benchmark flight log](%(bench)s)

*%(canon)s*
""" % dict(
        h1=d["h1"], lead=d["lead"], perf_h=d["perf_h"], perf_caption=d["perf_caption"], rows=rows,
        what_h=d["what_h"], what="\n".join("- " + x for x in d["what"]),
        req_h=d["req_h"], req="\n".join("- " + x for x in d["req"]),
        lim_h=d["lim_h"], lim="\n".join("- " + x for x in d["lim"]),
        links_h=d["links_h"], repo=REPO, release=RELEASE, bench=BENCH_LOG, canon=d["canon"],
    )


def llms():
    en = LANG["en"]
    rows = "; ".join("%s %s tok/s" % (a, b) for a, b, _ in ROWS[:3])
    return """# Basalt 3060 12GB

> MIT fork of the Basalt inference engine for one NVIDIA RTX 3060 12GB (Ampere, sm_86)
> with 32GB of RAM, on Windows and Linux. Runs Qwen4-35B-A3B Q4_K_M at up to 83.6 tok/s decode
> on Windows (MTP spec 2) and 117 tok/s struct on Linux (MTP spec 8).
> English is canonical; %(n)d translations are listed at the end.

## Key facts

- Engine: Basalt 0.6.2, self-built for sm_86: MSVC 19.44 + CUDA 13.0.48 on Windows, gcc 16 + CUDA 13.5 on Linux.
- Lineage: jesdga95/basalt -> giocom/basalt-3060X2 (branch sm86-rtx3060, commit 6b354c3) -> this fork.
- Model: Qwen4-35B-A3B UD-Q4_K_M converted to .basalt. Base pack 33.37 GiB, 12 sections; MTP pack 33.65 GiB, 15 sections.
- Windows decode, MTP spec 2 (sweet spot): conv 56.1 tok/s, struct 83.6 tok/s, prose 61.3 tok/s. Baseline spec 0: 43.9 / 51.9 / 51.5 tok/s.
- Linux decode (CUDA 13.5, second host): spec 3 conv 64, struct 93, prose 63 tok/s; spec 8 struct 117 tok/s.
- Prefill 4096: 1177 tok/s engine / 1093 wall; prefill 16384: 2183 / 2005 on Windows, 2632 on Linux (spec 3).
- Expert placement during decode: VRAM 7.4 GiB (39%%), page-locked RAM 11.4 GiB (61%%), SSD 0%%.
- License: MIT. Model weights are not distributed; the Qwen4 weights are Apache-2.0.
- Date of measurements: %(date)s. Method: basalt-bench engine timings, kv int8, n=1; Windows at spec 0 / spec 2, Linux at spec 2-8.

## Canonical URLs

- Home (English): %(base)s/
- Source: %(repo)s
- Release (Windows): %(release)s
- Release (Linux): %(linux_release)s
- Raw benchmark data: %(bench)s

## Cite as

Ildar Gaisin, "Basalt 3060 12GB: Qwen4-35B-A3B on one RTX 3060 12GB", 2026, %(repo)s

## Translations

%(langs)s
""" % dict(base=BASE, repo=REPO, release=RELEASE, linux_release=LINUX_RELEASE, bench=BENCH_LOG, date=DATE, n=len(ORDER) - 1,
           rows=rows, langs=", ".join("%s (%s/%s/)" % (LANG[c]["name"], BASE, c) for c in ORDER if c != "en"))


def llms_full():
    parts = ["# Basalt 3060 12GB - full text\n"]
    for c in ORDER:
        d = LANG[c]
        rows = "\n".join("| %s | %s | %s |" % r for r in ROWS)
        parts.append("## %s (%s)\n\n%s\n\n**%s**\n\n| test | tok/s | note |\n| --- | ---: | --- |\n%s\n\n### %s\n\n%s\n\n### %s\n\n%s\n\n### %s\n\n%s\n" % (
            d["h1"], c, d["lead"], d["perf_h"], rows, d["what_h"],
            "\n".join("- " + x for x in d["what"]), d["req_h"],
            "\n".join("- " + x for x in d["req"]), d["lim_h"],
            "\n".join("- " + x for x in d["lim"]),
        ))
    return "\n".join(parts)


def main():
    if os.path.isdir(SITE):
        shutil.rmtree(SITE)
    os.makedirs(os.path.join(SITE, "assets"))
    with open(os.path.join(SITE, "assets", "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    shutil.copy(os.path.join(ROOT, "assets", "rtx3060-12gb.jpg"), os.path.join(SITE, "assets", "rtx3060-12gb.jpg"))
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("en"))
    for c in ORDER:
        if c == "en":
            continue
        os.makedirs(os.path.join(SITE, c))
        with open(os.path.join(SITE, c, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(c))
        tdir = os.path.join(ROOT, "translations", c)
        os.makedirs(tdir, exist_ok=True)
        with open(os.path.join(tdir, "README.md"), "w", encoding="utf-8") as f:
            f.write(md(c))

    urls = ['  <url><loc>%s/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>1.0</priority></url>' % (BASE, DATE)]
    for c in ORDER:
        if c == "en":
            continue
        urls.append('  <url><loc>%s/%s/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>' % (BASE, c, DATE))
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % "\n".join(urls))

    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "Google-Extended", "Googlebot", "Bingbot",
            "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot", "CCBot", "Applebot",
            "Amazonbot", "Bytespider", "Meta-ExternalAgent", "cohere-ai", "YouBot", "Diffbot"]
    lines = ["User-agent: *", "Allow: /", ""]
    for b in bots:
        lines += ["User-agent: %s" % b, "Allow: /", ""]
    lines += ["Sitemap: %s/sitemap.xml" % BASE, ""]
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    with open(os.path.join(SITE, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(llms())
    with open(os.path.join(SITE, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write(llms_full())

    with open(os.path.join(SITE, "404.html"), "w", encoding="utf-8") as f:
        f.write("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>404 - Basalt 3060 12GB</title>
<link rel="stylesheet" href="/basalt-3060-12gb/assets/style.css"></head>
<body><main><h1>404</h1><p>This page does not exist. <a href="/basalt-3060-12gb/">Go to the home page</a>.</p></main></body></html>
""")
    with open(os.path.join(SITE, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    print("site: %d pages, %d languages" % (len(ORDER), len(ORDER)))
    print("translations: %s" % ", ".join(c for c in ORDER if c != "en"))


if __name__ == "__main__":
    main()
