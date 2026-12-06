# SEO & GEO optimization

How this repository and its site are built to be found and quoted by **search engines** (SEO) and
**generative answer engines** (GEO): ChatGPT, Claude, Perplexity, Gemini, Copilot and the crawlers
behind them. Everything below is generated from one source, `tools/build_site.py`; no facts are
invented and no images are used.

- **Site:** <https://ildargiv.github.io/basalt-3060-12gb/>
- **Canonical:** the English page. Override the base URL with `SITE_BASE_URL` when building.

## SEO

- **Unique title** (< 60 chars) and **meta description** (~150–160 chars) per page, natural
  keyword use: `RTX 3060 12GB`, `sm_86`, `Ampere GA106`, `Qwen4-35B-A3B`, `Q4_K_M`, `MoE`,
  `Windows`, `CUDA 13`, `Basalt`, `expert offload`, `32GB RAM`.
- **Canonical URL** and `lang` on every page; `dir="rtl"` for Arabic and Urdu.
- **Semantic HTML5**: `header/nav/main/section/footer`, one `h1`, `h2` per section, real `table`
  with `caption` and `scope`, `code`, `details/summary` FAQ.
- **Open Graph + Twitter Card**, `theme-color`, `author`, `robots` (`max-snippet:-1`,
  `max-image-preview:large`).
- **`robots.txt`** allows all crawlers and points to `sitemap.xml`; **`sitemap.xml`** lists every
  language with `lastmod`.
- **Internal links**: README → translations → docs → benchmarks → raw data → release.
- **Performance**: static HTML, no JavaScript, one small CSS file, no external fonts or trackers.
- **Accessibility**: skip link, landmark elements, table headers, `aria-label` on the language
  switcher, light/dark via `prefers-color-scheme`, `prefers-reduced-motion`.
- **Structured data** (`application/ld+json`, schema.org): `WebSite`, `SoftwareSourceCode`,
  `Dataset`, and `FAQPage` on the English page.

## GEO

- **Answer-first**: the first paragraph states what it is, the card, the model and the speed.
- **Stable entities**: `Basalt 3060 12GB`, `NVIDIA RTX 3060 12 GB (Ampere, sm_86)`,
  `Qwen4-35B-A3B Q4_K_M`, `Basalt 0.6.2`. One name per thing, units always explicit.
- **Citable numbers with a source**: every figure links to `BENCHMARKS.md`, the raw JSON in the
  flight log, or the release. The date of measurement is stated.
- **Calibration, not marketing**: `n=1`, `under-traffic`, `not measured`, `non-anchor`,
  "self-built packs are slower than official ones" — the limits are written next to the numbers.
- **`llms.txt`** (repo root and site) and **`llms-full.txt`** (site): a curated fact sheet plus the
  full text, in the llmstxt.org style, with a "Cite as" line.
- **AI-crawler friendly `robots.txt`**: explicit `Allow` for `GPTBot`, `OAI-SearchBot`,
  `ChatGPT-User`, `Google-Extended`, `Googlebot`, `Bingbot`, `ClaudeBot`, `Claude-Web`,
  `anthropic-ai`, `PerplexityBot`, `CCBot`, `Applebot`, `Amazonbot`, `Bytespider`,
  `Meta-ExternalAgent`, `cohere-ai`, `YouBot`, `Diffbot`.
- **Freshness**: `dateModified` in JSON-LD, "Last updated" in the README, dated flight-log entries.
- **Hreflang**: `en`, `zh-Hans`, `hi`, `es`, `ar`, `pt`, `ru`, `ja`, `fr`, `de`, `id`, `bn`, `ur`,
  `ko`, `tr`, `vi`, plus `x-default`.

## Languages

Targets are the languages with **80M+ speakers** ([Ethnologue 2026](https://www.ethnologue.com/insights/ethnologue200/)):
English, Mandarin Chinese, Hindi, Spanish, Arabic, Portuguese, Russian, Japanese, French, German,
Indonesian, Bengali, Urdu, Korean, Turkish, Vietnamese, Marathi, Telugu, Swahili, Hausa, Punjabi,
Tagalog, Tamil, Persian, Nigerian Pidgin. Arabic dialects stay on the `ar` page and Chinese
varieties on `zh-Hans`. Each has a landing page in `site/<code>/` and a Markdown mirror in
`translations/<code>/README.md`. English is canonical; translations carry the same numbers.

## Rebuild

```bash
python tools/build_site.py            # writes site/ and translations/
SITE_BASE_URL=https://example.org python tools/build_site.py
```

Publishing: the `site/` directory is pushed to the `gh-pages` branch and served by GitHub Pages.
