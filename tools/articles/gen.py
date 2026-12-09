#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate long trilingual technical / AI articles for BOUHAJ TECH.

Each article spec produces:
  articles/<slug>/index.html         (Arabic in the DOM; matches the site template)
  i18n/articles--<slug>.json         (rows [ar, en, fr] consumed by /i18n.js)

Code blocks are plain <pre><code> (site.js adds a copy button at runtime and a
reading-progress bar). i18n.js skips <pre>/<code>, so code is never translated.
Run from the repo root:  python3 tools/articles/gen.py
"""
import html, json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# ---- the two <style> blocks, copied verbatim from existing articles ----
STYLE_A = (':root{color-scheme:dark;--bg:#030806;--panel:#07120d;--line:#17442d;--neon:#39ff88;--cyan:#00e5ff;--text:#e8fff1;--muted:#9ab6a5}'
'*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -10%,#10351f 0,transparent 42%),var(--bg);color:var(--text);font:16px/1.95 system-ui,"IBM Plex Sans Arabic",sans-serif}.wrap{width:min(850px,calc(100% - 28px));margin:auto;padding:18px 0 60px}.top{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.top a,.related a{color:var(--neon)}.top a{border:1px solid var(--line);padding:6px 12px;border-radius:999px;text-decoration:none}.brand{font:700 13px monospace;color:var(--neon);direction:ltr}.hero{text-align:center;padding:42px 8px 26px}.pill{color:var(--neon);border:1px solid var(--line);border-radius:999px;padding:4px 12px;font:12px monospace;direction:ltr;display:inline-block}.hero h1{font-size:clamp(27px,6vw,44px);line-height:1.4;margin:15px 0}.hero p{color:var(--muted);max-width:720px;margin:auto}.meta{font-size:12px;color:var(--muted);margin-top:14px}.content{background:linear-gradient(145deg,#09170f,#050b08);border:1px solid var(--line);border-radius:18px;padding:clamp(17px,4vw,30px)}.intro{font-size:17px;color:#d5ecdd}.content h2{font-size:21px;color:var(--neon);margin:28px 0 8px}.content p,.content li{color:#c7ddce}.content pre{direction:ltr;text-align:left;white-space:pre-wrap;overflow:auto;background:#020604;border:1px solid var(--line);border-radius:12px;padding:15px;color:#aaf5c5;font:13px/1.8 monospace}.related{border-top:1px solid var(--line);margin-top:28px;padding-top:18px}.related h2{color:var(--cyan)}.related li{margin:5px 0}.note{font-size:12px;color:var(--muted)}footer{margin-top:24px;color:var(--muted);font-size:12px;text-align:center}a:focus-visible{outline:2px solid var(--cyan);outline-offset:3px}')
STYLE_B = ('/* BOUHAJ TECH unified reading experience */:root{color-scheme:dark;--bg:#0b1220;--panel:#142236;--line:#2b435b;--green:#39d6b0;--cyan:#8db7ff;--text:#edf5ff;--muted:#a6b8cb;--gold:#f4c66a}body{background:radial-gradient(ellipse at 12% 0%,rgba(50,105,153,.18),transparent 38%),radial-gradient(ellipse at 90% 15%,rgba(28,166,135,.12),transparent 32%),#0b1220;color:var(--text)}.wrap{width:min(1020px,calc(100% - 30px))}.brand{color:#63e3c5!important}.back,.pill{border-color:#36516b;background:rgba(20,34,54,.72);color:#c4d9ed}.hero h1{color:#f2f7ff}.hero p,.meta{color:#a6b8cb}.toc,.article,.lesson,.content,.module,.notice,.principles{background:linear-gradient(150deg,#17283c,#111e2e);border-color:#2b435b;box-shadow:0 12px 30px rgba(0,0,0,.14)}.notice{color:#f1d99d}a{color:#70dfc4}.code,pre,code{border-color:#36516b}.task{background:#183346;border-color:#36516b}.foot{color:#a6b8cb}@media(max-width:720px){.layout{grid-template-columns:1fr!important}.wrap{width:calc(100% - 22px)}}@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;animation:none!important;transition:none!important}}')

COMMENT = ("<!--\n  \U0001f44b أهلاً يا من تقرأ المصدر. أنا محمد بوهاج.\n"
           "  إن وجدت ثغرة، كن بطلاً وأبلغني: wa.me/212618439834 · /.well-known/security.txt\n"
           "  Hello, source reader. Found a bug? Be a hero, tell me first.\n-->")

def T(ar, en, fr): return {'ar': ar, 'en': en, 'fr': fr}

# translatable-row registry per article
def build(spec, rows):
    def reg(tri):
        if tri['ar'] not in seen:
            seen.add(tri['ar']); rows.append([tri['ar'], tri['en'], tri['fr']])
        return html.escape(tri['ar'])
    seen = set()
    slug = spec['slug']
    title = spec['title']; desc = spec['desc']; kw = spec['keywords_ar']
    url = f"https://go.bouhaj.com/articles/{slug}/"
    # register common + head strings
    reg(T('العربية', 'Arabic', 'Arabe'))
    reg(title)
    back = T('← كل المقالات', '← All articles', '← Tous les articles')
    foot_link = T('جميع المقالات', 'All articles', 'Tous les articles')
    meta_line = T('إعداد: Mohamed Bouhaj · مقال مجاني · قراءة معرفية',
                  'By Mohamed Bouhaj · Free article · In-depth read',
                  'Par Mohamed Bouhaj · Article gratuit · Lecture approfondie')
    related_h = T('مقالات ذات صلة', 'Related articles', 'Articles connexes')

    # body sections
    body = [f'<p class="intro">{reg(spec["intro"])}</p>']
    for i, sec in enumerate(spec['sections'], 1):
        body.append(f'<section id="part-{i}"><h2>{reg(sec["h"])}</h2>')
        for blk in sec['body']:
            if 'p' in blk:
                body.append(f'<p>{reg(blk["p"])}</p>')
            elif 'code' in blk:
                body.append(f'<pre><code>{html.escape(blk["code"])}</code></pre>')
            elif 'note' in blk:
                body.append(f'<div class="note"><strong>{reg(T("ملحوظة","Note","Note"))}:</strong> {reg(blk["note"])}</div>')
            elif 'task' in blk:
                body.append(f'<div class="note"><strong>{reg(T("تمرين","Exercise","Exercice"))}:</strong> {reg(blk["task"])}</div>')
        body.append('</section>')
    # related
    rel_items = ''.join(f'<li><a href="{href}">{reg(lbl)}</a></li>' for href, lbl in spec.get('related', []))
    related = f'<section class="related"><h2>{reg(related_h)}</h2><ul>{rel_items}</ul></section>' if rel_items else ''

    ld = {"@context": "https://schema.org", "@type": "TechArticle", "headline": title['ar'],
          "description": desc['ar'], "inLanguage": "ar",
          "author": {"@type": "Person", "name": "Mohamed Bouhaj"},
          "publisher": {"@type": "Organization", "name": "BOUHAJ TECH", "url": "https://go.bouhaj.com/"},
          "mainEntityOfPage": url, "keywords": kw}
    at, ad = html.escape(title['ar']), html.escape(desc['ar'])
    AD = ('<div class="article-ad" style="margin:30px auto;max-width:720px" data-no-i18n>'
          '<ins class="adsbygoogle" style="display:block;text-align:center" data-ad-layout="in-article" '
          'data-ad-format="fluid" data-ad-client="ca-pub-5006130101466731" data-ad-slot="8680366877"></ins>'
          '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')
    doc = f"""<!doctype html>
{COMMENT}
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="object-src 'none'; base-uri 'self'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{at} | BOUHAJ TECH</title>
<meta name="description" content="{ad}"><meta name="keywords" content="{html.escape(kw)}">
<meta name="author" content="Mohamed Bouhaj"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="BOUHAJ TECH"><meta property="og:title" content="{at}"><meta property="og:description" content="{ad}"><meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{at}"><meta name="twitter:description" content="{ad}">
<meta name="theme-color" content="#030806">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{STYLE_A}
{STYLE_B}</style>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=3">
<script src="/assets/site.js?v=1" defer></script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5006130101466731" crossorigin="anonymous"></script>
<meta property="og:image" content="https://go.bouhaj.com/assets/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="BOUHAJ TECH"><meta name="twitter:image" content="https://go.bouhaj.com/assets/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
</head>
<body><div class="wrap">
<header class="top"><a href="/articles/">{reg(back)}</a><a href="/">BOUHAJ TECH</a><span class="brand">BOUHAJ TECH / ACADEMY</span></header>
<header class="hero"><span class="pill">{html.escape(spec['pill'])}</span><h1>{at}</h1><p>{ad}</p><div class="meta">{reg(meta_line)}</div></header>
<main class="content">{''.join(body)}{related}
{AD}</main>
<footer>© Mohamed Bouhaj · BOUHAJ TECH · <a href="/articles/">{reg(foot_link)}</a></footer>
</div><script src="/i18n.js?v=7" defer></script>
<script src="/assets/greet.js" defer></script>
</body></html>
"""
    return doc


def main():
    from article_content import ARTICLES  # authored specs
    made = []
    for spec in ARTICLES:
        rows = []
        doc = build(spec, rows)
        d = f"{ROOT}/articles/{spec['slug']}"
        os.makedirs(d, exist_ok=True)
        open(f"{d}/index.html", 'w', encoding='utf-8').write(doc)
        json.dump(rows, open(f"{ROOT}/i18n/articles--{spec['slug']}.json", 'w', encoding='utf-8'), ensure_ascii=False)
        wc = len(re.sub(r'<[^>]+>', ' ', doc).split())
        made.append((spec['slug'], wc, len(rows)))
    for s, wc, r in made:
        print(f"  {s:34s} ~{wc:4d} words  ({r} i18n rows)")
    print(f"Generated {len(made)} articles.")


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    main()
