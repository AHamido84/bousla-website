# موقع بوصلة الإنسان

موقع ثابت (HTML/CSS/JS) + نقطة إرسال واحدة للفورم `/api/submit`، تشتغل على الاستضافتين:

| الاستضافة | ملف الفورم | مكان التوكن |
|---|---|---|
| Vercel (مؤقت) | `api/submit.js` | Environment Variable باسم `MONDAY_TOKEN` |
| Hostinger | `api/submit.php` + `.htaccess` | ملف `private/config.php` **خارج** `public_html`: `<?php return ['MONDAY_TOKEN'=>'...'];` |

## النقل لـ Hostinger
1. ارفع كل الملفات (ما عدا `api/submit.js` و`vercel.json` و`.vercelignore`) إلى `public_html`.
2. أنشئ `private/config.php` بجوار `public_html` (مستوى أعلى) وضع فيه التوكن.
3. وجّه الدومين، وفعّل SSL من لوحة Hostinger.

## تعديلات سريعة (داخل index.html)
- `const CFG={linkedin:'',instagram:'',booking:'...'}` — روابط LinkedIn وInstagram (أي رابط فاضي يُخفى زره تلقائيًا).
- `const PARTNERS=[],STORIES=[]` — قسم الشركاء والتجارب مخفي لحد ما يتضاف محتوى حقيقي.

## Monday
البورد 5108026540 — الجروبات حسب حالة الليد: كل طلب جديد يدخل جروب «جديد — لم يتم التواصل» (`group_mm9ef3ce`) بحالة «جديد»، ونوعه يُسجل في عمود المصدر («الموقع — جهات» / «الموقع — أفراد» / «الموقع — ورش»). كل طلب يرسل تنبيه Monday لـ 4 مستخدمين.

## الصفحات الداخلية (SEO)
صفحات الخدمات والمقالات و404 و`sitemap.xml` تتولد من `tools/build.py` (المحتوى في `tools/content_pages.py` و`tools/content_articles.py`):
```
python3 tools/build.py
```
ارفع ملفات HTML الناتجة مع التعديل. المقالات مسودات (`draft=True`): عليها `noindex` وخارج الـ sitemap لحد ما تتراجع؛ غيّرها لـ `False` وأعد التشغيل للنشر. لو عدّلت أسئلة الـ FAQ في `index.html` عدّل الـ JSON-LD في `<head>` بنفس النص.

## التتبع
الأحداث تُدفع على `dataLayer` (form_submit_success, booking_click, individual_booking_click, cta_click, whatsapp_click). أضف كود GTM أو GA4 في `<head>` وهتشتغل تلقائيًا (فيه بلوك GA4 جاهز متعلّق عليه `TODO: GA4 ID`). وكمان بتتبعت لـ Vercel Web Analytics بأسماء: `wa_click`, `email_click`, `form_submit`, `booking_click` (لازم تفعيل Web Analytics وSpeed Insights من لوحة Vercel، والأحداث المخصصة تحتاج خطة Pro). مصدر الزيارة (UTM) يُحفظ 30 يوم ويتبعت مع كل طلب ومع رابط صفحة الحجز.
