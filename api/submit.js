// Vercel serverless function: POST /api/submit  ->  Monday.com
// Set env var MONDAY_TOKEN in Vercel (Project → Settings → Environment Variables).
// Same contract as api/submit.php (used on Hostinger).
const BOARD_ID = 5108026540;
const API_VERSION = '2026-10';
// Board groups follow the lead's status, so every new lead lands in the "new" group; the lead type goes into the source column.
const NEW_GROUP = 'group_mm9ef3ce';
const NEW_STATUS = 'جديد';
const SOURCES = { org: 'الموقع — جهات', ind: 'الموقع — أفراد', ws: 'الموقع — ورش' };
const AUD_LABEL = { org: 'جهة', ind: 'فرد', ws: 'استضافة ورشة' };
const NOTIFY_USERS = [79792126, 115275119, 120406950, 122266775];
const TYPE_MAP = {
  org: { 'التقييم السلوكي للقيادات': 'التقييم السلوكي للقيادات', 'تقييم فرق العمل': 'تقييم فرق العمل', 'شراكة استشارية': 'شراكة استشارية', 'استفسار آخر': 'استفسار جهة' },
  ind: { 'اللقاء التعريفي المجاني (30 دقيقة)': 'لقاء تعريفي مجاني (فرد)', 'التقييم السلوكي + جلسة قراءة النتائج': 'تقييم + جلسة قراءة (فرد)', 'استفسار آخر': 'استفسار فرد' },
  ws: { 'تطوير القيادات': 'ورشة: تطوير القيادات', 'تطوير قادة الفرق التطوعية': 'ورشة: قادة الفرق التطوعية', 'التوجيه المهني لطلاب الثانوي': 'ورشة: التوجيه المهني' },
};
const COL = { person: 'text_mm961w74', email: 'email_mm96wbf5', phone: 'text_mm969rgh', source: 'dropdown_mm96cgte', status: 'color_mm9644nh', type: 'color_mm9rajhq', utm: 'text_mm9rn6wr', notes: 'long_text_mm96yvmy' };

const clean = (v, n = 300) => String(v ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n);
const hits = new Map();

async function monday(query, variables) {
  const r = await fetch('https://api.monday.com/v2', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: process.env.MONDAY_TOKEN, 'API-Version': API_VERSION },
    body: JSON.stringify({ query, variables }),
  });
  const j = await r.json();
  if (!r.ok || j.errors || j.error_message) throw new Error(JSON.stringify(j.errors || j.error_message || r.status));
  return j.data;
}

module.exports = async (req, res) => {
  if (req.method !== 'POST') return res.status(405).json({ ok: false });
  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0] || 'x';
  const now = Date.now(); const h = (hits.get(ip) || []).filter(t => now - t < 600000);
  if (h.length >= 10) return res.status(429).json({ ok: false, error: 'rate' });
  hits.set(ip, [...h, now]);

  let b = req.body; if (typeof b === 'string') { try { b = JSON.parse(b); } catch { b = {}; } }
  b = b || {};
  if (b.website) return res.json({ ok: true });            // honeypot
  if (Number(b.elapsed) < 3000) return res.json({ ok: true }); // too fast = bot
  const aud = ['org', 'ind', 'ws'].includes(b.audience) ? b.audience : null;
  const name = clean(b.name, 120), org = clean(b.org, 160), email = clean(b.email, 160), msg = clean(b.message, 3000);
  let phone = clean(b.phone, 30).replace(/[٠-٩]/g, d => d.charCodeAt(0) - 1632).replace(/[۰-۹]/g, d => d.charCodeAt(0) - 1776).replace(/[\s\-().]/g, '').replace(/^00/, '+');
  const errors = {};
  if (!aud) errors.audience = 1;
  if (!name) errors.name = 1;
  if (!/^\S+@\S+\.\S+$/.test(email)) errors.email = 1;
  if (aud !== 'ind' && !org) errors.org = 1;
  if (aud === 'ind') { if (/^(\+?966|0)?5\d{8}$/.test(phone)) phone = '+966' + phone.slice(-9); else if (!/^\+?\d{8,15}$/.test(phone)) errors.phone = 1; }
  if (!msg) errors.message = 1;
  const typeLabel = aud && TYPE_MAP[aud][clean(b.type)];
  if (!typeLabel) errors.type = 1;
  if (Object.keys(errors).length) return res.status(422).json({ ok: false, errors });
  if (!process.env.MONDAY_TOKEN) return res.status(503).json({ ok: false, error: 'not_configured' });

  const ft = b.first_touch || {}, lt = b.last_touch || {};
  const utmStr = lt.utm_source ? [lt.utm_source, lt.utm_medium, lt.utm_campaign].filter(Boolean).map(x => clean(x, 80)).join(' / ') : 'مباشر';
  const when = new Date().toLocaleString('ar-SA-u-nu-latn', { timeZone: 'Asia/Riyadh', dateStyle: 'medium', timeStyle: 'short' });
  const fmt = (t) => ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid', 'referrer', 'landing']
    .filter(k => t[k]).map(k => `${k}: ${clean(t[k], 200)}`).join(' | ') || '—';
  const notes = [
    msg, '',
    `نوع الزائر: ${AUD_LABEL[aud]}`,
    `الطلب: ${clean(b.type)}`,
    `آخر مصدر: ${fmt(lt)}`,
    `أول مصدر: ${fmt(ft)}`,
    `الصفحة: ${clean(b.page, 300)}`,
    `التاريخ: ${when} (الرياض)`,
  ].join('\n');

  const cols = {
    [COL.person]: name,
    [COL.email]: { email, text: email },
    [COL.source]: { labels: [SOURCES[aud]] },
    [COL.status]: { label: NEW_STATUS },
    [COL.type]: { label: typeLabel },
    [COL.utm]: utmStr,
    [COL.notes]: { text: notes },
  };
  if (phone) cols[COL.phone] = phone;

  try {
    const d = await monday(
      `mutation($b:ID!,$g:String!,$n:String!,$c:JSON!){create_item(board_id:$b,group_id:$g,item_name:$n,column_values:$c,create_labels_if_missing:true){id}}`,
      { b: BOARD_ID, g: NEW_GROUP, n: aud === 'ind' ? name : org, c: JSON.stringify(cols) });
    const id = d.create_item.id;
    const text = `طلب جديد من الموقع — ${AUD_LABEL[aud]}: ${typeLabel} — ${name}${org ? ' / ' + org : ''} — المصدر: ${utmStr}`;
    await Promise.allSettled(NOTIFY_USERS.map(u => monday(
      `mutation($u:ID!,$t:ID!,$x:String!){create_notification(user_id:$u,target_id:$t,text:$x,target_type:Project){text}}`,
      { u, t: id, x: text })));
    return res.json({ ok: true });
  } catch (e) {
    console.error('monday_error', e.message, JSON.stringify({ aud, name, org, email, phone, typeLabel, msg }));
    return res.status(502).json({ ok: false, error: 'upstream' });
  }
};
