/* mashharawi.com, slab rebar calculator: the page.
   Reads the form, runs SlabCalc.calculate (engine.js) and shows the figures.
   Nothing is sent anywhere; "Send on WhatsApp" copies the summary and opens
   the WhatsApp chat (mwWaLink in site.js names the page). */
(function () {
  'use strict';
  var E = window.SlabCalc;
  var AR = document.documentElement.getAttribute('dir') === 'rtl';
  var T = AR ? {
    t: 'طن', kg: 'كجم', m: 'م', bars: 'سيخ', dia: 'قطر',
    err: { area: 'أدخل مساحة السقف بالمتر المربع.', areaMax: 'المساحة كبيرة جداً لهذا التقدير.', dia: 'اختر قطراً من القائمة.',
      spacing: 'المسافة بين الأسياخ بين 5 و60 سم.', extra: 'نسبة الإضافة بين 0 و50%.', noMesh: 'أضف شبكة واحدة على الأقل.' },
    head: 'السلام عليكم أستاذ عمر، تقدير حديد سقف من حاسبة الموقع:',
    area: 'المساحة', bottom: 'الشبكة السفلية', top: 'الشبكة العلوية', extra: 'إضافة التراكب وبقايا القص',
    each: 'كل', cm: 'سم', order: 'الطلب بأسياخ 12 م', total: 'الإجمالي',
    ask: ['الدرجة (Grade 60 / 80): ', 'مدينة المشروع: ', 'الشركة: '],
    copied: 'تم نسخ التقدير، الصقه في المحادثة', copyFail: 'افتح واتساب واكتب الكميات'
  } : {
    t: 't', kg: 'kg', m: 'm', bars: 'bars', dia: 'Ø',
    err: { area: 'Enter the slab area in square metres.', areaMax: 'The area is too large for this estimate.', dia: 'Pick a diameter from the list.',
      spacing: 'Bar spacing must be between 5 and 60 cm.', extra: 'The allowance must be between 0 and 50%.', noMesh: 'Add at least one mesh.' },
    head: 'Hello Omar, a slab rebar estimate from the site calculator:',
    area: 'Area', bottom: 'Bottom mesh', top: 'Top mesh', extra: 'Allowance for laps and offcuts',
    each: '@', cm: 'cm', order: 'Order in 12 m bars', total: 'Total',
    ask: ['Grade (60 / 80): ', 'Project city: ', 'Company: '],
    copied: 'Estimate copied, paste it in the chat', copyFail: 'Open WhatsApp and type the quantities'
  };
  var $ = function (id) { return document.getElementById(id); };
  var num = function (id) { var v = $(id).value; return v === '' ? NaN : Number(v); };
  var f = function (x, d) { return Number(x).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); };

  function sync() {
    $('sB2').hidden = $('sBsame').checked;
    var top = $('sTop').value;
    $('sTopRow').hidden = top === 'none';
    $('sT2').hidden = top === 'none' || $('sTsame').checked;
  }

  function mesh(p) {
    var same = $(p + 'same').checked;
    var d1 = num(p + '1d'), s1 = num(p + '1s');
    return { d1: d1, s1: s1, d2: same ? d1 : num(p + '2d'), s2: same ? s1 : num(p + '2s') };
  }

  function areaValue() {
    var l = num('sLen'), w = num('sWid');
    if (l > 0 && w > 0) { $('sArea').value = String(Math.round(l * w * 100) / 100); }
    return num('sArea');
  }

  var last = null;
  function run() {
    sync();
    var meshes = [mesh('sB')];
    if ($('sTop').value === 'full') meshes.push(mesh('sT'));
    var input = { area: areaValue(), meshes: meshes, extraPct: num('sExtra') || 0 };
    var r = E.calculate(input);
    var msg = $('sMsg');
    if (!r.ok) {
      var seen = {};
      msg.textContent = r.errors.map(function (e) { return seen[e.code] ? '' : (seen[e.code] = 1, T.err[e.code]); }).filter(Boolean).join(' ');
      msg.hidden = false; $('sOut').hidden = true; last = null; return;
    }
    msg.hidden = true; $('sOut').hidden = false;
    $('oKgm2').textContent = f(r.kgPerM2, 2);
    $('oNet').textContent = f(r.net.t, 2);
    $('oOrder').textContent = f(r.order.t, 2);
    $('oBars').textContent = f(r.order.bars, 0);
    $('sRows').innerHTML = r.byDia.map(function (x) {
      return '<tr><td class="num">' + x.d + '</td><td class="num">' + f(x.netM, 0) + '</td><td class="num">' + f(x.bars, 0) +
        '</td><td class="num">' + f(x.orderKg, 0) + '</td><td class="num strong">' + f(x.t, 2) + '</td></tr>';
    }).join('');
    $('tBars').textContent = f(r.order.bars, 0);
    $('tKg').textContent = f(r.order.kg, 0);
    $('tT').textContent = f(r.order.t, 2);
    last = { input: input, r: r };
  }

  function meshText(m) {
    return m.d1 === m.d2 && m.s1 === m.s2
      ? T.dia + ' ' + m.d1 + ' ' + T.each + ' ' + m.s1 + ' ' + T.cm
      : T.dia + ' ' + m.d1 + ' ' + T.each + ' ' + m.s1 + ' ' + T.cm + ' / ' + T.dia + ' ' + m.d2 + ' ' + T.each + ' ' + m.s2 + ' ' + T.cm;
  }

  function summary() {
    var i = last.input, r = last.r, lines = [T.head];
    lines.push(T.area + ': ' + f(i.area, 2) + ' m²');
    lines.push(T.bottom + ': ' + meshText(i.meshes[0]));
    if (i.meshes[1]) lines.push(T.top + ': ' + meshText(i.meshes[1]));
    lines.push(T.extra + ': ' + f(i.extraPct, 0) + '%');
    lines.push(T.order + ':');
    r.byDia.forEach(function (x) { lines.push('  ' + T.dia + ' ' + x.d + ' mm · ' + x.bars + ' ' + T.bars + ' · ' + f(x.t, 2) + ' ' + T.t); });
    lines.push(T.total + ': ' + f(r.order.t, 2) + ' ' + T.t);
    return lines.concat(T.ask).join('\n');
  }

  document.querySelectorAll('#slab input, #slab select').forEach(function (el) {
    el.addEventListener('input', run);
    el.addEventListener('change', run);
  });
  ['sLen', 'sWid'].forEach(function (id) { $(id).addEventListener('input', function () { if (!(num('sLen') > 0 && num('sWid') > 0)) return; run(); }); });
  $('sArea').addEventListener('input', function () { $('sLen').value = ''; $('sWid').value = ''; });

  $('sSend').addEventListener('click', function () {
    if (!last) return;
    var b = this, label = b.textContent, done = function (ok) { b.textContent = ok ? T.copied : T.copyFail; setTimeout(function () { b.textContent = label; }, 6000); };
    try { navigator.clipboard.writeText(summary()).then(function () { done(true); }, function () { done(false); }); } catch (e) { done(false); }
    window.open(window.mwWaLink ? window.mwWaLink() : 'https://wa.me/message/D6ABM7QFWVSPB1', '_blank', 'noopener');
  });

  run();
})();
