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
البورد 5108026540 — الجروبات: جهات `group_mm9rv1kx`، أفراد `group_mm9rz6b7`، ورش `group_mm9rfkgv`. كل طلب يرسل تنبيه Monday لـ 4 مستخدمين.

## التتبع
الأحداث تُدفع على `dataLayer` (form_submit_success, booking_click, individual_booking_click, cta_click, whatsapp_click). أضف كود GTM أو GA4 في `<head>` وهتشتغل تلقائيًا. مصدر الزيارة (UTM) يُحفظ 30 يوم ويتبعت مع كل طلب ومع رابط صفحة الحجز.
