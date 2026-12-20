#!/usr/bin/env python3
"""Generate the static inner pages (service pages, articles, 404), sitemap.xml and llms.txt.

Run from the repo root:  python3 tools/build.py
Content lives in tools/content_pages.py and tools/content_articles.py. Output HTML is committed;
Vercel serves the files as-is (no build step). index.html and privacy.html are edited by hand.
"""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from content_pages import PAGES
from content_articles import ARTICLES, ARTICLES_INDEX

B = 'https://www.bawsalat-alinsansa.com'
TODAY = '2026-12-20'
ORG = {'@id': B + '/#org'}
WA = 'https://wa.me/966590555525'
ANALYTICS = True

def esc(s): return html.escape(s, quote=True)

def analytics():
    if not ANALYTICS: return ''
    return '''<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};window.si=window.si||function(){(window.siq=window.siq||[]).push(arguments)};</script>
<script defer src="/_vercel/insights/script.js"></script>
<script defer src="/_vercel/speed-insights/script.js"></script>
<!-- TODO: GA4 ID — when the owner supplies a GA4 Measurement ID, uncomment and replace G-XXXXXXXXXX
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-XXXXXXXXXX');</script>
-->'''

def head(title, desc, path, ld=None, noindex=False, og_type='website', image=None, top_comment=''):
    url = B + (path or "")
    img = image or (B + '/a/og.jpg')
    robots = 'noindex, follow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1'
    ldtxt = ''
    if ld:
        ldtxt = '<script type="application/ld+json">\n' + json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False, indent=1) + '\n</script>'
    canon = '' if path is None else f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
    return f'''<!DOCTYPE html>{top_comment}
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{canon}<meta name="robots" content="{robots}">
<meta name="theme-color" content="#16272B">
<meta property="og:type" content="{og_type}"><meta property="og:locale" content="ar_SA"><meta property="og:site_name" content="بوصلة الإنسان">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@kkgg07">
<link rel="icon" href="/a/favicon.png"><link rel="apple-touch-icon" href="/a/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&family=Noto+Naskh+Arabic:wght@500;600;700&display=swap">
<link rel="stylesheet" href="/a/site.css">
{analytics()}
{ldtxt}
</head>
<body>
'''

NAV = [('/', 'الرئيسية'), ('/#about', 'عن بوصلة'), ('/#solutions', 'حلول الجهات'), ('/#individuals', 'خدمات الأفراد'), ('/#workshops', 'الورش والشراكات'), ('/#contact', 'تواصل معنا')]
SERVICES = [('/birkman', 'مقياس بيركمان'), ('/birkman-results-session', 'جلسة قراءة النتائج'), ('/leadership-assessment', 'التقييم السلوكي للقيادات'), ('/leadership-development', 'تطوير القيادات'), ('/career-guidance', 'التوجيه المهني'), ('/workshops', 'الورش التطويرية'), ('/khaled-alghamdi', 'عن المؤسس خالد الغامدي')]

def header():
    li = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)
    dr = ''.join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f'''<header id="hdr">
  <div class="wrap nav">
    <a href="/" class="logo" aria-label="بوصلة الإنسان"><img src="/a/logo_full.png" alt="بوصلة الإنسان" width="520" height="143"></a>
    <ul class="links">{li}</ul>
    <a href="/#contact" class="btn btn-p">ناقش احتياج فريقك</a>
    <button class="burger" id="bg" aria-label="القائمة"><span></span><span></span></button>
  </div>
</header>
<nav class="drawer" id="dr" aria-label="القائمة">
  {dr}
  <a href="/#contact" class="btn btn-p" style="font:600 16px var(--sans)">ناقش احتياج فريقك</a>
</nav>
'''

SOC = open(os.path.join(os.path.dirname(__file__), 'social_icons.html'), encoding='utf-8').read().strip()
WA_ICON = '<svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.1-4.7-4-4.8-4.2-.1-.2-1.2-1.5-1.2-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.2 1.4 2.5 1.5.3.2.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.1z"/></svg>'

def footer_services_col(prefix=''):
    return '<div><h4>خدماتنا</h4><ul>' + ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in SERVICES) + '</ul></div>'

TM = '<p class="tm" style="font-size:12px;opacity:.75;margin-top:12px">Birkman® علامة تجارية مسجلة لشركة Birkman International, Inc.</p>'

def footer(tm=False):
    quick = '<div><h4>روابط سريعة</h4><ul><li><a href="/#about">عن بوصلة الإنسان</a></li><li><a href="/#solutions">حلول الجهات</a></li><li><a href="/#individuals">خدمات الأفراد</a></li><li><a href="/#workshops">الورش والشراكات</a></li><li><a href="/#contact">تواصل معنا</a></li><li><a href="/privacy">سياسة الخصوصية</a></li></ul></div>'
    return f'''<footer>
  <img src="/a/logo_light.png" class="big" alt="" aria-hidden="true" width="520" height="143" loading="lazy" decoding="async">
  <div class="wrap">
    <div class="fgr">
      <div><img src="/a/logo_light.png" class="fl" alt="بوصلة الإنسان" width="520" height="143" loading="lazy" decoding="async"><p style="font:700 22px var(--serif);color:#EDEBE3;margin-bottom:6px">نكتشف الإمكانات.. ونرسم مسارات التطوير.</p><p>بوصلة الإنسان (Human Compass) — مقاييس بيركمان والتطوير المهني والقيادي في السعودية</p></div>
      {quick}
      <div><h4>تابعونا</h4>{SOC}</div>
    </div>
    <div class="copy"><span>جميع الحقوق محفوظة لبوصلة الإنسان © <span id="cy">2026</span></span><a href="/privacy">سياسة الخصوصية</a></div>{TM if tm else ''}
  </div>
</footer>
<a href="{WA}" target="_blank" rel="noopener" class="wa" aria-label="واتساب">{WA_ICON}</a>
<script src="/a/site.js" defer></script>
</body>
</html>
'''

def crumbs(items):
    lis = ''.join((f'<li><a href="{h}">{t}</a></li>' if h else f'<li aria-current="page">{t}</li>') for h, t in items)
    return f'<nav class="crumbs" aria-label="مسار التنقل"><ol>{lis}</ol></nav>'

def crumbs_ld(items, path):
    out = []
    for i, (h, t) in enumerate(items):
        out.append({'@type': 'ListItem', 'position': i + 1, 'name': t, 'item': B + (h if h else path)})
    return {'@type': 'BreadcrumbList', '@id': B + path + '#breadcrumb', 'itemListElement': out}

def faq_html(faqs, title='أسئلة شائعة'):
    items = ''.join(f'<div class="fq{" open" if i == 0 else ""}"><button aria-expanded="{"true" if i == 0 else "false"}">{q}<i></i></button><div class="a"><div><p>{a}</p></div></div></div>' for i, (q, a) in enumerate(faqs))
    return f'<section class="faqblock" id="faq"><h2>{title}</h2><!-- FAQ text must stay identical to the FAQPage JSON-LD in <head> -->{items}</section>'

def strip(s): return re.sub(r'\s+', ' ', re.sub(r'<!--.*?-->|<[^>]+>', '', s)).strip()

def qa_html(qa):
    # Question-style H2 sections. Their text is mirrored word-for-word into the FAQPage JSON-LD.
    return '\n'.join(f'<h2>{q}</h2>\n<p>{a}</p>' for q, a in qa)

def faq_ld(faqs, path):
    return {'@type': 'FAQPage', '@id': B + path + '#faq', 'inLanguage': 'ar', 'mainEntity': [{'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in faqs]}

def cta(title='ابدأ بلقاء تعريفي مجاني', text='30 دقيقة للتعرّف على احتياجك والإجابة عن استفساراتك، بدون أي التزام.'):
    return f'''<div class="cta-band"><div><h2>{title}</h2><p>{text}</p></div><div class="btns"><a href="/?aud=ind#contact" class="btn btn-p">احجز اللقاء التعريفي المجاني</a><a href="{WA}" target="_blank" rel="noopener" class="btn btn-g">تواصل عبر واتساب</a></div></div>'''

def related(items):
    return '<section><h2>صفحات ذات صلة</h2><div class="related">' + ''.join(f'<a href="{h}">{t}<small>{d}</small></a>' for h, t, d in items) + '</div></section>'

def hero(crumb_items, kicker, h1, answer, img=None, ctas=True, extra=''):
    art = ''
    if img:
        art = f'<div class="art"><img src="{img[0]}" alt="{img[1]}" width="{img[2]}" height="{img[3]}" fetchpriority="high"></div>'
    btns = f'<div class="ctas"><a href="/?aud=ind#contact" class="btn btn-p">احجز لقاءً تعريفيًا مجانيًا</a><a href="{WA}" target="_blank" rel="noopener" class="btn btn-g">واتساب</a></div>' if ctas else ''
    return f'''<main>
<section class="phero"><div class="wrap phgrid"><div>
{crumbs(crumb_items)}
<span class="kicker">{kicker}</span>
<h1>{h1}</h1>
<p class="answer">{answer}</p>{extra}
{btns}
</div>{art}</div></section>
'''

def write(path, content):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(content)
    print('wrote', path)

def build_page(p):
    path = '/' + p['slug']
    items = [('/', 'الرئيسية'), (None, p['crumb'])]
    ld = [crumbs_ld(items, path), faq_ld(p['faqs'], path),
          {'@type': 'WebPage', '@id': B + path + '#webpage', 'url': B + path, 'name': p['title'], 'description': p['desc'], 'inLanguage': 'ar', 'isPartOf': {'@id': B + '/#website'}, 'breadcrumb': {'@id': B + path + '#breadcrumb'}}]
    if p.get('qa'): ld[1]['mainEntity'] = faq_ld(p['qa'] + p['faqs'], path)['mainEntity']
    if p.get('person'):
        ld.append(p['person'])
        ld[-2]['mainEntity'] = {'@id': B + '/#khaled'}
        ld[-2]['@type'] = 'ProfilePage'
    else:
        svc = {'@type': 'Service', '@id': B + path + '#service', 'name': p['service'], 'serviceType': p.get('service_type', p['service']), 'description': re.sub(r'<[^>]+>', '', p['answer']), 'url': B + path, 'provider': ORG, 'areaServed': {'@type': 'Country', 'name': 'المملكة العربية السعودية'}, 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': B + '/#contact'}, 'inLanguage': 'ar'}
        if p.get('service_alt'): svc['alternateName'] = p['service_alt']
        if p.get('audience'): svc['audience'] = {'@type': 'Audience', 'audienceType': p['audience']}
        ld.append(svc)
    img = p.get('img')
    out = head(p['title'], p['desc'], path, ld) + header() + hero(items, p['kicker'], p['h1'], p['answer'], img, extra=p.get('hero_extra', ''))
    out += f'<section class="pbody"><div class="wrap"><article class="prose">\n{p["body"].replace("{{QA}}", qa_html(p.get("qa", [])))}\n{cta(*p.get("cta", ()))}\n{faq_html(p["faqs"])}\n{related(p["related"])}\n</article></div></section>\n</main>\n' + footer(p.get('tm', p['slug'].startswith('birkman')))
    write(p['slug'] + '.html', out)

def build_article(a):
    path = '/articles/' + a['slug']
    items = [('/', 'الرئيسية'), ('/articles', 'المقالات'), (None, a['crumb'])]
    art = {'@type': 'Article', '@id': B + path + '#article', 'headline': a['h1'], 'description': a['desc'], 'inLanguage': 'ar', 'url': B + path, 'mainEntityOfPage': B + path,
           'author': {'@id': B + '/#khaled'}, 'publisher': ORG, 'datePublished': a['published'], 'dateModified': a['modified'], 'image': B + '/a/og.jpg'}
    ld = [crumbs_ld(items, path), art]
    if a.get('faqs'): ld.append(faq_ld(a['faqs'], path))
    meta = f'<div class="meta"><span>بقلم: <a href="/khaled-alghamdi">خالد الغامدي</a></span><span>نُشر: <time datetime="{a["published"]}">{a["published_ar"]}</time></span><span>آخر تحديث: <time datetime="{a["modified"]}">{a["modified_ar"]}</time></span></div>'
    top = '\n<!-- DRAFT: needs owner review — noindex and excluded from sitemap until the owner approves -->' if a.get('draft') else ''
    out = head(a['title'], a['desc'], path, ld, noindex=a.get('draft', False), og_type='article', top_comment=top) + header() + hero(items, 'مقالات بوصلة الإنسان', a['h1'], a['answer'], None, ctas=False, extra=meta)
    body = a['body'] + '\n' + cta() + '\n' + (faq_html(a['faqs']) if a.get('faqs') else '') + '\n' + related(a['related'])
    out += f'<section class="pbody"><div class="wrap"><article class="prose">\n{body}\n</article></div></section>\n</main>\n' + footer()
    write('articles/' + a['slug'] + '.html', out)

def build_articles_index():
    path = '/articles'
    items = [('/', 'الرئيسية'), (None, 'المقالات')]
    lst = {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': B + '/articles/' + a['slug'], 'name': a['h1']} for i, a in enumerate(ARTICLES)]}
    ld = [crumbs_ld(items, path), {'@type': 'CollectionPage', '@id': B + path + '#page', 'url': B + path, 'name': ARTICLES_INDEX['title'], 'description': ARTICLES_INDEX['desc'], 'inLanguage': 'ar', 'isPartOf': {'@id': B + '/#website'}, 'publisher': ORG, 'mainEntity': lst}]
    draft = any(a.get('draft') for a in ARTICLES)
    top = '\n<!-- DRAFT: needs owner review — noindex until the articles are approved -->' if draft else ''
    lis = ''.join(f'<li><a href="/articles/{a["slug"]}"><h2>{a["h1"]}</h2><p>{a["desc"]}</p></a></li>' for a in ARTICLES)
    out = head(ARTICLES_INDEX['title'], ARTICLES_INDEX['desc'], path, ld, noindex=draft, top_comment=top) + header() + hero(items, 'المعرفة', ARTICLES_INDEX['h1'], ARTICLES_INDEX['answer'], None, ctas=False)
    out += f'<section class="pbody"><div class="wrap"><ul class="alist">{lis}</ul></div></section>\n</main>\n' + footer()
    write('articles/index.html', out)

def build_404():
    out = head('الصفحة غير موجودة | بوصلة الإنسان', 'الصفحة التي تبحث عنها غير موجودة. عد إلى الصفحة الرئيسية لبوصلة الإنسان أو تواصل معنا.', None, noindex=True).replace('content="noindex, follow"', 'content="noindex"') + header()
    out += f'''<main><section class="e404"><div class="wrap">
<div class="code" aria-hidden="true">404</div>
<h1>الصفحة غير موجودة</h1>
<p class="muted" style="max-width:52ch;margin:14px auto 0">ربما تغيّر رابط الصفحة أو أُزيلت. يمكنك العودة إلى الصفحة الرئيسية، أو التواصل معنا وسنساعدك في الوصول إلى ما تبحث عنه.</p>
<div class="ctas"><a href="/" class="btn btn-p">العودة إلى الرئيسية</a><a href="/#contact" class="btn btn-g">تواصل معنا</a></div>
</div></section></main>
''' + footer()
    write('404.html', out)

def build_sitemap():
    urls = [('/', TODAY), ('/privacy', TODAY)] + [('/' + p['slug'], TODAY) for p in PAGES]
    pub = [a for a in ARTICLES if not a.get('draft')]
    if pub:
        urls.append(('/articles', TODAY))
        urls += [('/articles/' + a['slug'], a['modified']) for a in pub]
    body = ''.join(f'  <url>\n    <loc>{B}{"" if u == "/" else u}{"/" if u == "/" else ""}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n' for u, d in urls)
    write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(__file__), '..'))
    build_404()
    for p in PAGES: build_page(p)
    for a in ARTICLES: build_article(a)
    if ARTICLES: build_articles_index()
    build_sitemap()
