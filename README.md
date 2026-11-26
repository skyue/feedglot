这是Feedglot项目页，用来与用户交流，大家使用过程中有任何问题均可提交issue。

关于Feedglot项目介绍，见：[Feedglot：一款支持沉浸式翻译的RSS阅读器 » 拾月的博客](https://www.skyue.com/feedglot.html)

## Website languages

The GitHub Pages website includes 14 languages: English, Simplified Chinese,
Traditional Chinese, Japanese, Korean, Spanish, French, Portuguese (Brazil),
Russian, Arabic, Indonesian, Vietnamese, Thai, and Malay.

Each language has static home, roadmap, changelog, and support pages. Language
menus keep the current page type. Legal documents retain their original English
and Simplified Chinese text; the legal-page language menu opens localized homepages.
Existing English and Chinese URLs are retained. The old support.html#zh-Hans
entry links and redirects to support-zh.html.

Edit the canonical page structure in templates/, translations in i18n/site.tsv
(English key followed by the 12 additional translations), and shared UI strings
in i18n/shared.json. Chinese originals are retained in templates/. No runtime
translation service or API key is used. Rebuild and validate with Python 3:

```sh
python3 scripts/build.py
python3 scripts/validate.py
python3 -m http.server 8768 --bind 127.0.0.1
```

Commit the generated HTML along with its sources. GitHub Pages serves the static
files directly; no build dependency or hosting migration is required.
