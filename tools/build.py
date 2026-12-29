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
TODAY = '2026-12-21'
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
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@khalidghamdi_sa">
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
TM_GALLUP = '<p class="tm" style="font-size:12px;opacity:.75;margin-top:4px">Gallup® و CliftonStrengths® علامتان تجاريتان مسجلتان لشركة Gallup, Inc.</p>'

def footer(tm=False, tm_gallup=False):
    quick = '<div><h4>روابط سريعة</h4><ul><li><a href="/#about">عن بوصلة الإنسان</a></li><li><a href="/#solutions">حلول الجهات</a></li><li><a href="/#individuals">خدمات الأفراد</a></li><li><a href="/#workshops">الورش والشراكات</a></li><li><a href="/#contact">تواصل معنا</a></li><li><a href="https://business.bawsalat-alinsansa.com/">الشركات والموارد البشرية</a></li><li><a href="https://students.bawsalat-alinsansa.com/">الطلاب والمدارس</a></li><li><a href="/gallup">مقياس جالوب لنقاط القوة</a></li><li><a href="/privacy">سياسة الخصوصية</a></li></ul></div>'
    return f'''<footer>
  <img src="/a/logo_light.png" class="big" alt="" aria-hidden="true" width="520" height="143" loading="lazy" decoding="async">
  <div class="wrap">
    <div class="fgr">
      <div><img src="/a/logo_light.png" class="fl" alt="بوصلة الإنسان" width="520" height="143" loading="lazy" decoding="async"><p style="font:700 22px var(--serif);color:#EDEBE3;margin-bottom:6px">نكتشف الإمكانات.. ونرسم مسارات التطوير.</p><p>بوصلة الإنسان (Human Compass) — مقاييس بيركمان والتطوير المهني والقيادي في السعودية</p></div>
      {quick}
      <div><h4>تابعونا</h4>{SOC}</div>
    </div>
    <div class="copy"><span>جميع الحقوق محفوظة لبوصلة الإنسان © <span id="cy">2026</span></span><a href="/privacy">سياسة الخصوصية</a></div>{TM if tm else ''}{TM_GALLUP if tm_gallup else ''}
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
    if p.get('about'): ld[2]['about'] = p['about']
    if p.get('qa'): ld[1]['mainEntity'] = faq_ld(p['qa'] + p['faqs'], path)['mainEntity']
    if p.get('person'):
        ld.append(p['person'])
        ld[-2]['mainEntity'] = {'@id': B + '/#khaled'}
        ld[-2]['@type'] = 'ProfilePage'
    elif p.get('no_service'):
        pass  # informational page: WebPage + BreadcrumbList + FAQPage only
    else:
        svc = {'@type': 'Service', '@id': B + path + '#service', 'name': p['service'], 'serviceType': p.get('service_type', p['service']), 'description': re.sub(r'<[^>]+>', '', p['answer']), 'url': B + path, 'provider': ORG, 'areaServed': {'@type': 'Country', 'name': 'المملكة العربية السعودية'}, 'availableChannel': {'@type': 'ServiceChannel', 'serviceUrl': B + '/#contact'}, 'inLanguage': 'ar'}
        if p.get('service_alt'): svc['alternateName'] = p['service_alt']
        if p.get('audience'): svc['audience'] = {'@type': 'Audience', 'audienceType': p['audience']}
        ld.append(svc)
    img = p.get('img')
    out = head(p['title'], p['desc'], path, ld) + header() + hero(items, p['kicker'], p['h1'], p['answer'], img, extra=p.get('hero_extra', ''))
    out += f'<section class="pbody"><div class="wrap"><article class="prose">\n{p["body"].replace("{{QA}}", qa_html(p.get("qa", [])))}\n{cta(*p.get("cta", ()))}\n{faq_html(p["faqs"])}\n{related(p["related"])}\n</article></div></section>\n</main>\n' + footer(p.get('tm', p['slug'].startswith('birkman')), p.get('tm_gallup', False))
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
    out += f'<section class="pbody"><div class="wrap"><article class="prose">\n{body}\n</article></div></section>\n</main>\n' + footer('birkman' in a['slug'], 'gallup' in a['slug'])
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

EN = dict(
 title='Birkman Assessment in Saudi Arabia | Human Compass',
 desc='Human Compass (بوصلة الإنسان) offers the Birkman assessment, results debriefs and leadership development for teams and individuals in Saudi Arabia.',
 h1='Birkman Assessment and Leadership Development in Saudi Arabia | Human Compass',
 answer='Human Compass (Bawsalat Al-Insan, بوصلة الإنسان) is a Saudi consultancy that uses the Birkman Method to help organizations and individuals understand interests, usual behavior, needs and stress behavior. We run Birkman assessments, results debriefs, leadership development and team workshops for HR teams, leadership teams, government entities and universities across Saudi Arabia.',
 faqs=[
  ('Do you deliver sessions in English?','Sessions, debriefs and workshops are delivered in Arabic. English-speaking HR teams and decision makers are welcome to contact us to discuss a project.'),
  ('Is Human Compass the official Birkman website?','No. Human Compass is an independent Saudi consultancy that uses the Birkman Method in its services. Birkman® is a registered trademark of Birkman International, Inc.'),
  ('How do we start?','Book a free 30-minute introductory call through the contact form or WhatsApp. We learn about your goals and explain how the assessment works.'),
 ],
)

def build_en():
    path = '/en'
    items = [('/', 'Home'), (None, 'English')]
    ld = [{'@type': 'BreadcrumbList', '@id': B + path + '#breadcrumb', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': B + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'English', 'item': B + path}]},
          {'@type': 'FAQPage', '@id': B + path + '#faq', 'inLanguage': 'en', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in EN['faqs']]},
          {'@type': 'WebPage', '@id': B + path + '#webpage', 'url': B + path, 'name': EN['title'], 'description': EN['desc'], 'inLanguage': 'en', 'isPartOf': {'@id': B + '/#website'}, 'about': ORG, 'breadcrumb': {'@id': B + path + '#breadcrumb'}},
          {'@type': 'Service', '@id': B + path + '#service', 'name': 'Birkman assessment and leadership development', 'alternateName': ['Birkman Method', 'Birkman test', 'Birkman debrief'], 'serviceType': 'Birkman assessment', 'description': EN['answer'], 'url': B + path, 'provider': ORG, 'areaServed': {'@type': 'Country', 'name': 'Saudi Arabia'}, 'availableLanguage': 'ar', 'inLanguage': 'en'}]
    h = head(EN['title'], EN['desc'], path, ld)
    h = h.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">').replace('<meta property="og:locale" content="ar_SA">', '<meta property="og:locale" content="en_US"><meta property="og:locale:alternate" content="ar_SA">').replace('<meta property="og:site_name" content="بوصلة الإنسان">', '<meta property="og:site_name" content="Human Compass">')
    h = h.replace('<link rel="canonical"', HREFLANG + '\n<link rel="canonical"')
    nav = [('/', 'العربية'), ('/birkman', 'Birkman'), ('/khaled-alghamdi', 'Founder'), ('/#contact', 'Contact')]
    LA = ' lang="ar"'
    li = ''.join(f'<li><a href="{u}"{LA if u == "/" else ""}>{t}</a></li>' for u, t in nav)
    hdr = f"""<header id="hdr">
  <div class="wrap nav">
    <a href="/" class="logo" aria-label="Human Compass"><img src="/a/logo_full.png" alt="Human Compass (بوصلة الإنسان) logo" width="520" height="143"></a>
    <ul class="links">{li}</ul>
    <a href="/#contact" class="btn btn-p">Contact us</a>
    <button class="burger" id="bg" aria-label="Menu"><span></span><span></span></button>
  </div>
</header>
<nav class="drawer" id="dr" aria-label="Menu">{''.join(f'<a href="{u}">{t}</a>' for u, t in nav)}</nav>
"""
    crumbs_html = '<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/" lang="ar">الرئيسية</a></li><li aria-current="page">English</li></ol></nav>'
    faqs = ''.join(f'<div class="fq{" open" if i == 0 else ""}"><button aria-expanded="{"true" if i == 0 else "false"}">{q}<i></i></button><div class="a"><div><p>{a}</p></div></div></div>' for i, (q, a) in enumerate(EN['faqs']))
    body = f"""<main>
<section class="phero"><div class="wrap phgrid"><div>
{crumbs_html}
<span class="kicker">Human Compass · بوصلة الإنسان</span>
<h1>{EN['h1']}</h1>
<p class="answer">{EN['answer']}</p>
<div class="ctas"><a href="/#contact" class="btn btn-p">Book a free 30-minute intro call</a><a href="{WA}" target="_blank" rel="noopener" class="btn btn-g">WhatsApp</a></div>
</div><div class="art"><img src="/a/head.webp" alt="Illustration of a human head representing the Birkman behavioral assessment" width="295" height="329" fetchpriority="high"></div></div></section>
<section class="pbody"><div class="wrap"><article class="prose">
<h2>What we offer</h2>
<h3>Birkman assessment for organizations and teams</h3>
<p>We apply the Birkman Method to leaders, teams and employees to understand differences in interests, usual behavior, needs and stress behavior. Results become reports, debrief sessions and development priorities that improve team communication and leadership development. Birkman is used as one input, never as the sole basis for a hiring decision. <a href="/birkman-for-organizations" lang="ar">Details in Arabic</a>.</p>
<h3>Behavioral assessment for leadership teams</h3>
<p>A consulting engagement in five stages: understanding the need, behavioral assessment, analysis, results reading, and development priorities for leaders and teams. <a href="/leadership-assessment" lang="ar">Details in Arabic</a>.</p>
<h3>Birkman debrief for individuals</h3>
<p>A free 30-minute intro call, then the online Birkman questionnaire, then a 90-minute results session that links your report to your career and goals. <a href="/birkman-results-session" lang="ar">Details in Arabic</a>.</p>
<h3>Leadership development and workshops</h3>
<p>Leadership coaching, future-leaders programs, Birkman team workshops, volunteer team leader workshops, and career guidance programs for high schools. <a href="/workshops" lang="ar">Details in Arabic</a>.</p>

<h2>How we work</h2>
<ol>
<li><b>Intro call:</b> a free 30-minute call to understand your goals.</li>
<li><b>Assessment:</b> participants complete the Birkman questionnaire online.</li>
<li><b>Results reading:</b> individual or group debrief sessions.</li>
<li><b>Development priorities:</b> practical recommendations linked to your work context.</li>
</ol>
<p>Sessions and workshops are delivered remotely or in person within Saudi Arabia. All sessions are delivered in Arabic. <!-- OPTIONAL: add English sessions if offered --></p>

<h2>Founder</h2>
<p>Human Compass was founded by <a href="/khaled-alghamdi">Khaled Alghamdi</a>, a behavioral and career assessment consultant and leadership and career coach. His experience includes the Birkman Method, Gallup CliftonStrengths, career and leadership coaching, and LMI leadership development programs.</p>

<h2>Organizations we have worked with</h2>
<p>King Khalid University, Princess Nourah bint Abdulrahman University, and the King Abdulaziz Center for National Dialogue.</p>

<div class="cta-band"><div><h2>Start with a free intro call</h2><p>30 minutes to understand your needs and answer your questions, with no commitment. You can also email <a href="mailto:info@bawsalat-alinsansa.com">info@bawsalat-alinsansa.com</a>.</p></div><div class="btns"><a href="/#contact" class="btn btn-p">Contact form</a><a href="{WA}" target="_blank" rel="noopener" class="btn btn-g">WhatsApp</a></div></div>
<section class="faqblock" id="faq"><h2>Frequently asked questions</h2><!-- FAQ text must stay identical to the FAQPage JSON-LD in <head> -->{faqs}</section>
</article></div></section>
</main>
"""
    foot = f"""<footer>
  <div class="wrap">
    <div class="copy"><span>© <span id="cy">2026</span> Human Compass (بوصلة الإنسان) — Birkman assessments and career and leadership development in Saudi Arabia</span><a href="/privacy" lang="ar">سياسة الخصوصية</a></div>
    <p class="tm" style="font-size:12px;opacity:.75;margin-top:12px">Birkman® is a registered trademark of Birkman International, Inc.</p>
  </div>
</footer>
<a href="{WA}" target="_blank" rel="noopener" class="wa" aria-label="WhatsApp">{WA_ICON}</a>
<script src="/a/site.js" defer></script>
</body>
</html>
"""
    write('en.html', h + hdr + body + foot)

HREFLANG = f'<link rel="alternate" hreflang="ar" href="{B}/">\n<link rel="alternate" hreflang="en" href="{B}/en">\n<link rel="alternate" hreflang="x-default" href="{B}/">'

def build_sitemap():
    urls = [('/', TODAY), ('/en', TODAY), ('/privacy', TODAY)] + [('/' + p['slug'], TODAY) for p in PAGES]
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
    build_en()
    build_sitemap()
