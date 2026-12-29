/* Shared behaviour for inner pages: drawer, FAQ accordion, reveal, social links, analytics events. */
(()=>{const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const CFG={linkedin:'https://www.linkedin.com/in/khaled-alghamdi-46329a1b1',instagram:'https://www.instagram.com/khalidghamdi_sa',x:'https://x.com/khalidghamdi_sa',tiktok:'https://www.tiktok.com/@khalidghamdi_sa',snapchat:'https://www.snapchat.com/@kkgg_07'};
$$('[data-link]').forEach(a=>{const u=CFG[a.dataset.link];if(u)a.href=u;else a.style.display='none'});
const bg=$('#bg'),dr=$('#dr');if(bg&&dr){bg.addEventListener('click',()=>dr.classList.toggle('open'));$$('#dr a').forEach(a=>a.addEventListener('click',()=>dr.classList.remove('open')))}
$$('.fq button').forEach(b=>b.addEventListener('click',()=>{const f=b.parentElement,o=!f.classList.contains('open');$$('.fq').forEach(x=>{x.classList.remove('open');x.querySelector('button').setAttribute('aria-expanded','false')});if(o){f.classList.add('open');b.setAttribute('aria-expanded','true')}}));
const io='IntersectionObserver' in window?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.1}):null;
$$('.rv').forEach(el=>io?io.observe(el):el.classList.add('in'));
const wa=$('.wa');if(wa){const f=()=>wa.classList.toggle('show',scrollY>200);addEventListener('scroll',f,{passive:true});f()}
const cy=$('#cy');if(cy)cy.textContent=new Date().getFullYear();
/* analytics: Vercel Web Analytics custom events + dataLayer (GTM/GA4 if added later) */
window.dataLayer=window.dataLayer||[];
const track=(name,data={})=>{try{window.va&&window.va('event',{name,data});dataLayer.push({event:name,...data});window.gtag&&gtag('event',name,data)}catch(e){}};
window.bhTrack=track;
document.addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;const h=a.getAttribute('href')||'',loc=location.pathname;
if(h.includes('wa.me/'))track('wa_click',{location:loc});else if(h.startsWith('mailto:'))track('email_click',{location:loc});else if(a.dataset.ev==='booking_click')track('booking_click',{location:loc})});
})();
