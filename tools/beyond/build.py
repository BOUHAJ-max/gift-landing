#!/usr/bin/env python3
"""Build /beyond-the-body/ (book landing + free sample chapters) in ar/en/fr
from book.json and the en/ar/fr/*.txt sample sections. Mirrors the novel pages."""
import glob, html, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BOOK = json.load(open(f'{HERE}/book.json', encoding='utf-8'))
OUT = ROOT + BOOK['path'].rstrip('/')
BASE = 'https://go.bouhaj.com'
LANGS = ['ar', 'en', 'fr']
COVER = BOOK['cover']
KINDLE = BOOK['kindle']
AD_UNIT = '<div class="article-ad" style="margin:30px auto;max-width:720px" data-no-i18n><ins class="adsbygoogle" style="display:block;text-align:center" data-ad-layout="in-article" data-ad-format="fluid" data-ad-client="ca-pub-5006130101466731" data-ad-slot="8680366877"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>'
PATH = BOOK['path']                      # /beyond-the-body/

def slug_url(sid):                        # 01-note -> note
    return re.sub(r'^\d+-', '', sid)

def read(lang, sid):
    p = f'{HERE}/{lang}/{sid}.txt'
    return open(p, encoding='utf-8').read().strip() if os.path.exists(p) else None

def paras(text):
    return [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]

QUOTE = ('"', '“', '«', '‘', "'")

def render(text, skip_title=True):
    ps = paras(text)
    if skip_title: ps = ps[1:]
    out = []
    for p in ps:
        e = html.escape(p)
        if p.startswith('## '): out.append(f'<h2>{html.escape(p[3:])}</h2>')
        elif p.startswith(QUOTE) and p.rstrip().endswith(('"', '”', '»', '’', "'", '."', '.”', '.»')): out.append(f'<blockquote>{e}</blockquote>')
        elif p.startswith(('— ', '- ')) and len(p) < 160: out.append(f'<p class="mr-cite">{e}</p>')
        elif len(p) < 70 and not p.startswith(QUOTE) and not p.startswith(('— ', '- ')) and not p.rstrip().endswith(('.', '!', '?', '؟', '…', '»', '”', '"', '،', ',', ';', ':')): out.append(f'<h2>{e}</h2>')
        else: out.append(f'<p>{e}</p>')
    return '\n'.join(out)

def words(text): return len(re.findall(r'\w+', text or ''))

def head(page_title, desc, url, img):
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="object-src 'none'; base-uri 'self'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{BASE}{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="book"><meta property="og:site_name" content="BOUHAJ TECH"><meta property="og:title" content="{html.escape(page_title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{BASE}{url}"><meta property="og:image" content="{BASE}{img}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}{img}">
<meta name="author" content="Mohamed Bouhaj">
<meta name="theme-color" content="#0a101c">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Amiri:ital,wght@0,400;0,700;1,400&family=Lora:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=3">
<link rel="stylesheet" href="/assets/marudai.css?v=2">
<script src="/assets/site.js?v=1" defer></script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5006130101466731" crossorigin="anonymous"></script>
</head>
<body class="mr-page">
<div class="wrap">
<header class="top"><a class="brand" href="/">BOUHAJ TECH</a><a href="/#literary-shelf">المكتبة الأدبية</a><a href="{PATH}">الكتاب</a></header>
'''

LANG_JS = '''<script>
(()=>{const L=['ar','en','fr'];
function show(l){if(!L.includes(l))l='ar';let any=false;
document.querySelectorAll('.mr-text').forEach(a=>{a.hidden=a.lang!==l;if(!a.hidden)any=true});
const fb=document.querySelector('.mr-text[lang=en]'),note=document.querySelector('.mr-fallback');
if(!any&&fb){fb.hidden=false;if(note)note.hidden=false}else if(note)note.hidden=true;}
let l='ar';try{l=localStorage.getItem('lang')||'ar'}catch(e){}
show(l);document.addEventListener('site:lang',e=>show(e.detail));})();
</script>
'''

FOOT = '''<footer class="mr-foot"><p>© 2026 محمد بوهاج · جميع الحقوق محفوظة</p><p><a href="''' + KINDLE + '''" target="_blank" rel="noopener noreferrer">الكتاب الكامل على Amazon Kindle</a></p></footer>
</div>
''' + LANG_JS + '''<script src="/i18n.js?v=7" defer></script>
<script src="/assets/greet.js" defer></script>
</body>
</html>
'''

UI = {
 'المكتبة الأدبية': ('Literary library', 'Bibliothèque littéraire'),
 'الكتاب': ('The book', 'Le livre'),
 'العودة إلى الكتاب': ('Back to the book', 'Retour au livre'),
 'المقطع السابق': ('Previous section', 'Section précédente'),
 'المقطع التالي': ('Next section', 'Section suivante'),
 'عيّنة مجانية': ('Free sample', 'Extrait gratuit'),
 'دقيقة قراءة': ('min read', 'min de lecture'),
 'تابع الكتاب على Amazon': ('Continue the book on Amazon', 'Poursuivre le livre sur Amazon'),
 'أكمل الكتاب': ('Continue the book', 'Poursuivre le livre'),
 'لغة النص الأصلية: الإنجليزية. الترجمة العربية والفرنسية من إعداد الموقع.': ('Original language: English. Arabic and French translations by the site.', 'Langue originale : anglais. Traductions arabe et française réalisées par le site.'),
 'الترجمة إلى هذه اللغة قيد الإعداد؛ يُعرض النص الأصلي بالإنجليزية.': ('This translation is in progress; the original English text is shown.', 'La traduction dans cette langue est en cours ; le texte original anglais est affiché.'),
 '© 2026 محمد بوهاج · جميع الحقوق محفوظة': ('© 2026 Mohamed Bouhaj · All rights reserved', '© 2026 Mohamed Bouhaj · Tous droits réservés'),
 'الكتاب الكامل على Amazon Kindle': ('The full book on Amazon Kindle', 'Le livre complet sur Amazon Kindle'),
 'اقرأ العيّنة مجاناً': ('Read the sample free', 'Lire l’extrait gratuitement'),
 'اقرأ في تطبيق القراءة': ('Read in the reading app', 'Lire dans l’application'),
 'الكتاب كاملاً على Amazon': ('The full book on Amazon', 'Le livre complet sur Amazon'),
 'محتويات الكتاب': ('Book contents', 'Sommaire du livre'),
 'مجاني': ('Free', 'Gratuit'),
 'على Amazon': ('On Amazon', 'Sur Amazon'),
 'التنقل بين المقاطع': ('Section navigation', 'Navigation entre les sections'),
 'عيّنة من الكتاب': ('A sample of the book', 'Un extrait du livre'),
}

def i18n_rows(extra):
    rows = [[k, v[0], v[1]] for k, v in UI.items()] + extra
    seen, out = set(), []
    for r in rows:
        if r[0] not in seen: seen.add(r[0]); out.append(r)
    return out

def write_i18n(key, rows):
    json.dump(rows, open(f'{ROOT}/i18n/{key}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def L3(d): return (d['ar'], d['en'], d['fr'])

def main():
    secs = BOOK['sections']
    parts = BOOK['parts']
    frees = [s for s in secs if s.get('free')]
    os.makedirs(OUT, exist_ok=True)
    # clean stale free dirs
    keep = {slug_url(s['id']) for s in frees}
    for d in glob.glob(f'{OUT}/*/'):
        if os.path.basename(d.rstrip('/')) not in keep: shutil.rmtree(d)
    for f in glob.glob(f'{ROOT}/i18n/beyond--*.json'):
        if f.split('beyond--')[1][:-5] not in keep: os.remove(f)

    book_title_ar = BOOK['title']['ar']
    extra_book = [[f'{book_title_ar} | محمد بوهاج', f'{BOOK["title"]["en"]} | Mohamed Bouhaj', f'{BOOK["title"]["fr"]} | Mohamed Bouhaj'],
                  L3(BOOK['title']), L3(BOOK['subtitle']), L3(BOOK['by']), L3(BOOK['eyebrow'])]

    # ---------- free sample pages ----------
    for i, s in enumerate(frees):
        url = slug_url(s['id'])
        en = read('en', s['id']); mins = max(1, round(words(en) / 220))
        prev = frees[i-1] if i else None
        nxt = frees[i+1] if i + 1 < len(frees) else None
        t_ar = s['title']['ar']; lab_ar = s['label']['ar']
        page_title = f'{t_ar} | {book_title_ar}'
        rows = list(extra_book) + [L3(s['title']), L3(s['label']),
            [page_title, f'{s["title"]["en"]} | {BOOK["title"]["en"]}', f'{s["title"]["fr"]} | {BOOK["title"]["fr"]}'],
            [f'{mins} دقيقة قراءة', f'{mins} min read', f'{mins} min de lecture']]
        arts = []
        for lg in LANGS:
            txt = read(lg, s['id'])
            if txt is None: continue
            arts.append(f'<article class="mr-text" lang="{lg}" dir="{"rtl" if lg=="ar" else "ltr"}" data-no-i18n{" hidden" if lg!="ar" else ""}>\n<h1>{html.escape(paras(txt)[0])}</h1>\n{render(txt)}\n</article>')
        nav = '<nav class="mr-nav" aria-label="التنقل بين المقاطع">'
        nav += f'<a class="mr-prev" href="{PATH}{slug_url(prev["id"])}/"><small>المقطع السابق</small><span>{html.escape(prev["title"]["ar"])}</span></a>' if prev else '<span></span>'
        if nxt:
            nav += f'<a class="mr-next" href="{PATH}{slug_url(nxt["id"])}/"><small>المقطع التالي</small><span>{html.escape(nxt["title"]["ar"])}</span></a>'
            rows.append(L3(nxt['title']))
        else:
            nav += f'<a class="mr-next mr-amazon" href="{KINDLE}" target="_blank" rel="noopener noreferrer"><small>أكمل الكتاب</small><span>تابع الكتاب على Amazon</span></a>'
        if prev: rows.append(L3(prev['title']))
        nav += '</nav>'
        body = f'''<main class="mr-main">
<div class="mr-kicker"><a href="{PATH}">{html.escape(book_title_ar)}</a><span>·</span><span>{html.escape(lab_ar)}</span><span>·</span><span>عيّنة مجانية</span><span>·</span><span>{mins} دقيقة قراءة</span></div>
<p class="mr-fallback" hidden>الترجمة إلى هذه اللغة قيد الإعداد؛ يُعرض النص الأصلي بالإنجليزية.</p>
{chr(10).join(arts)}
{AD_UNIT}
{nav}
</main>
'''
        ar_txt = read('ar', s['id']) or en
        desc = paras(ar_txt)[1][:155] if len(paras(ar_txt)) > 1 else t_ar
        d = f'{OUT}/{url}'; os.makedirs(d, exist_ok=True)
        open(f'{d}/index.html', 'w', encoding='utf-8').write(head(page_title, desc, f'{PATH}{url}/', COVER) + body + FOOT)
        write_i18n(f'beyond--{url}', i18n_rows(rows))

    # ---------- landing / index ----------
    rows = list(extra_book)
    toc = []
    for s in secs:
        if s.get('part'):
            p = parts[s['part']]
            toc.append(f'<li class="mr-toc-part"><span>{html.escape(p["label"]["ar"])}</span>{html.escape(p["title"]["ar"])}</li>')
            rows.append(L3(p['title'])); rows.append(L3(p['label']))
        if s.get('free'):
            url = slug_url(s['id'])
            toc.append(f'<li><a href="{PATH}{url}/"><span class="mr-num">{html.escape(s["label"]["ar"])}</span><span>{html.escape(s["title"]["ar"])}</span><em class="mr-free">مجاني</em></a></li>')
        else:
            toc.append(f'<li><a class="mr-locked" href="{KINDLE}" target="_blank" rel="noopener noreferrer"><span class="mr-num">{html.escape(s["label"]["ar"])}</span><span>{html.escape(s["title"]["ar"])}</span><em>على Amazon</em></a></li>')
        rows.append(L3(s['label'])); rows.append(L3(s['title']))

    n_free = len(frees)
    first = slug_url(frees[0]['id'])
    intro_ar = BOOK['desc']['ar']
    rows.append(L3(BOOK['desc']))
    body = f'''<main class="mr-main mr-index">
<section class="mr-hero">
<img class="mr-cover" src="{COVER}" alt="غلاف كتاب ما وراء الجسد لمحمد بوهاج" width="640" height="1024" fetchpriority="high">
<div>
<span class="mr-eyebrow">{html.escape(BOOK['eyebrow']['ar'])}</span>
<h1>{html.escape(book_title_ar)}</h1>
<p class="mr-sub">{html.escape(BOOK['subtitle']['ar'])}</p>
<p class="mr-by">{html.escape(BOOK['by']['ar'])}</p>
<p class="mr-stats"><span>كتاب كامل</span><span>·</span><span>{n_free} مقاطع مجانية</span><span>·</span><span>عربي · إنجليزي · فرنسي</span></p>
<div class="mr-actions"><a class="ds-btn ds-btn-primary" href="{PATH}{first}/">اقرأ العيّنة مجاناً</a><a class="ds-btn ds-btn-ghost" href="/reader/#/b/beyond">اقرأ في تطبيق القراءة</a><a class="ds-btn ds-btn-ghost" href="{KINDLE}" target="_blank" rel="noopener noreferrer">الكتاب كاملاً على Amazon</a></div>
<p class="mr-note">لغة النص الأصلية: الإنجليزية. الترجمة العربية والفرنسية من إعداد الموقع.</p>
</div>
</section>
<section class="mr-text mr-front" lang="ar" dir="rtl" data-no-i18n>
<h2>عيّنة من الكتاب</h2>
<p>{html.escape(intro_ar)}</p>
</section>
<section class="mr-text mr-front" lang="en" dir="ltr" data-no-i18n hidden>
<h2>A sample of the book</h2>
<p>{html.escape(BOOK['desc']['en'])}</p>
</section>
<section class="mr-text mr-front" lang="fr" dir="ltr" data-no-i18n hidden>
<h2>Un extrait du livre</h2>
<p>{html.escape(BOOK['desc']['fr'])}</p>
</section>
<section class="mr-toc" id="toc"><h2>محتويات الكتاب</h2><ol>{"".join(toc)}</ol></section>
</main>
'''
    rows += [['كتاب كامل', 'Full book', 'Livre complet'],
             [f'{n_free} مقاطع مجانية', f'{n_free} free sections', f'{n_free} sections gratuites'],
             ['عربي · إنجليزي · فرنسي', 'Arabic · English · French', 'Arabe · anglais · français']]
    desc = BOOK['desc']['ar']
    open(f'{OUT}/index.html', 'w', encoding='utf-8').write(head(f'{book_title_ar} | محمد بوهاج', desc, PATH, COVER) + body + FOOT)
    write_i18n('beyond', i18n_rows(rows))
    print('beyond: built', [slug_url(s['id']) for s in frees], 'free of', len(secs), 'sections')

if __name__ == '__main__':
    main()
