/* mashharawi.com, shared behaviour.
   Extracted verbatim from the original inline <script> in index.html so the
   English and Arabic pages share one implementation. No behavioural change. */
(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // mobile menu
  var btn = document.getElementById('menuBtn'), nav = document.getElementById('nav');
  if(btn && nav){
    btn.addEventListener('click', function(){
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function(e){
      if(e.target.tagName === 'A'){ nav.classList.remove('open'); btn.setAttribute('aria-expanded','false'); }
    });
  }

  // mobile menu, cinema header
  document.querySelectorAll('.c-header__menu').forEach(function(b){
    var h = b.closest('.c-header');
    b.addEventListener('click', function(){
      var open = h.classList.toggle('is-open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    h.addEventListener('click', function(e){
      if(e.target.tagName === 'A'){ h.classList.remove('is-open'); b.setAttribute('aria-expanded','false'); }
    });
  });

  // scroll reveal
  var items = document.querySelectorAll('.rise');
  if(reduce || !('IntersectionObserver' in window)){
    items.forEach(function(el){ el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, {rootMargin:'0px 0px -8% 0px', threshold:0.08});
    items.forEach(function(el){ io.observe(el); });
    // hero shows immediately on load
    document.querySelectorAll('.hero .rise').forEach(function(el){ el.classList.add('in'); });
  }

  // active nav link
  var links = {}, sections = [];
  document.querySelectorAll('nav a[href^="#"]').forEach(function(a){
    var id = a.getAttribute('href').slice(1), s = document.getElementById(id);
    if(s){ links[id] = a; sections.push(s); }
  });
  if('IntersectionObserver' in window){
    var spy = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){
          Object.keys(links).forEach(function(k){ links[k].removeAttribute('aria-current'); });
          if(links[en.target.id]) links[en.target.id].setAttribute('aria-current','true');
        }
      });
    }, {rootMargin:'-45% 0px -50% 0px'});
    sections.forEach(function(s){ spy.observe(s); });
  }

  // stamp printed calculator sheets with the date and time
  window.addEventListener('beforeprint', function(){
    // a plain YYYY-MM-DD HH:MM reads the same in both languages and keeps
    // its order inside right-to-left text
    var d = new Date(), z = function(n){ return (n < 10 ? '0' : '') + n; };
    var when = d.getFullYear() + '-' + z(d.getMonth() + 1) + '-' + z(d.getDate()) + ' ' + z(d.getHours()) + ':' + z(d.getMinutes());
    document.querySelectorAll('.calc').forEach(function(c){ c.setAttribute('data-printed', when); });
  });

  var yr = document.getElementById('yr');
  if(yr) yr.textContent = new Date().getFullYear();

  // WhatsApp: open Omar's chat with a first message that names the page the
  // visitor came from, so every inquiry shows its source. No tracking script;
  // the visitor sees the text and can change it before sending. The static
  // links keep the WhatsApp Business link, which still works without script.
  // Links added later (the floating quote button) are fixed on click.
  var WA_NUM = '966500590063', WA_OLD = 'wa.me/message/D6ABM7QFWVSPB1';
  var lang = (document.documentElement.getAttribute('lang') || 'en').slice(0, 2).toLowerCase();
  window.mwWaLink = function(){
    var p = location.pathname;
    var t = lang === 'ar' ? 'السلام عليكم أستاذ عمر، أتواصل معك من موقعك.\nالصفحة: ' + p
          : lang === 'zh' ? '您好，我通过您的网站联系您。\n页面：' + p
          : 'Hello Omar, I am contacting you from your website.\nPage: ' + p;
    return 'https://wa.me/' + WA_NUM + '?text=' + encodeURIComponent(t);
  };
  function waFix(a){ if(a && a.href && a.href.indexOf(WA_OLD) !== -1) a.href = window.mwWaLink(); }
  document.querySelectorAll('a[href*="' + WA_OLD + '"]').forEach(waFix);
  document.addEventListener('click', function(e){ waFix(e.target.closest && e.target.closest('a')); }, true);
})();
