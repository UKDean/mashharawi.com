/* ==========================================================================
   mashharawi.com, slab rebar calculator: the calculation engine
   --------------------------------------------------------------------------
   Estimates the reinforcing steel in a solid slab from its area and the
   mesh written on the drawing, with the same method as the note
   /writing/slab-tonnage-by-area/:

       kg per m2 of one direction = (1 / spacing in m) x mass per metre
       mass per metre             = 0.006165 x d^2  kg/m, rounded to three
                                    decimals as in the weight table note
                                    (12 mm: 0.888, 10 mm: 0.617), so every
                                    figure matches the published tables

   A mesh has two directions; each can have its own diameter and spacing.
   A slab has a bottom mesh and, optionally, a top mesh.

   On top of the net steel, one allowance in % covers laps, anchorage into
   beams and cutting offcuts (the note /writing/slab-rebar-quantity/ needed
   about 10% over the net steel). The order is then rounded up to whole
   12 m bars per diameter.

   What it does not include: beams, columns, chairs and spacers, ribbed
   (hordi) slabs, extra top bars over supports. The page says so.

   No DOM code: it runs in the browser (window.SlabCalc) and in Node.
   ========================================================================== */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.SlabCalc = factory();
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var K = 0.006165;                 // kg/m per mm^2, nominal
  var STOCK_M = 12;                 // stock bar length, m
  var DIAS = [8, 10, 12, 14, 16, 18, 20, 25, 32];
  var LIMITS = { areaMax: 100000, spacingMin: 5, spacingMax: 60, extraMax: 50 };

  function kgPerM(d) { return Math.round(K * d * d * 1000) / 1000; }

  // One direction of one mesh over the slab area: metres of bar.
  function directionLength(areaM2, spacingCm) { return areaM2 * 100 / spacingCm; }

  function check(input) {
    var errors = [];
    var a = Number(input.area);
    if (!(a > 0)) errors.push({ code: 'area' });
    else if (a > LIMITS.areaMax) errors.push({ code: 'areaMax' });
    var meshes = (input.meshes || []).filter(Boolean);
    if (!meshes.length) errors.push({ code: 'noMesh' });
    meshes.forEach(function (m, i) {
      [['d1', 's1'], ['d2', 's2']].forEach(function (k, j) {
        var d = Number(m[k[0]]), s = Number(m[k[1]]);
        if (DIAS.indexOf(d) < 0) errors.push({ code: 'dia', mesh: i, dir: j });
        if (!(s >= LIMITS.spacingMin && s <= LIMITS.spacingMax)) errors.push({ code: 'spacing', mesh: i, dir: j });
      });
    });
    var x = Number(input.extraPct || 0);
    if (!(x >= 0 && x <= LIMITS.extraMax)) errors.push({ code: 'extra' });
    return errors;
  }

  /* input: { area: m2, meshes: [{ d1, s1, d2, s2 }, ...], extraPct }
     returns { ok, errors } or { ok, kgPerM2, net: {kg, t}, order: {kg, t, bars},
     byDia: [{ d, netM, netKg, orderM, orderKg, bars, t }] } */
  function calculate(input) {
    var errors = check(input);
    if (errors.length) return { ok: false, errors: errors };
    var area = Number(input.area), extra = Number(input.extraPct || 0) / 100;
    var byD = {};
    input.meshes.filter(Boolean).forEach(function (m) {
      [[Number(m.d1), Number(m.s1)], [Number(m.d2), Number(m.s2)]].forEach(function (p) {
        var d = p[0];
        byD[d] = (byD[d] || 0) + directionLength(area, p[1]);
      });
    });
    var rows = Object.keys(byD).map(Number).sort(function (a, b) { return a - b; }).map(function (d) {
      var netM = byD[d], orderM = netM * (1 + extra);
      var bars = Math.ceil(orderM / STOCK_M - 1e-9);
      var orderKg = bars * STOCK_M * kgPerM(d);
      return { d: d, netM: netM, netKg: netM * kgPerM(d), orderM: orderM, bars: bars, orderKg: orderKg, t: orderKg / 1000 };
    });
    var netKg = rows.reduce(function (s, r) { return s + r.netKg; }, 0);
    var orderKg = rows.reduce(function (s, r) { return s + r.orderKg; }, 0);
    return {
      ok: true,
      kgPerM2: netKg / area,
      net: { kg: netKg, t: netKg / 1000 },
      order: { kg: orderKg, t: orderKg / 1000, bars: rows.reduce(function (s, r) { return s + r.bars; }, 0) },
      byDia: rows
    };
  }

  return { calculate: calculate, check: check, kgPerM: kgPerM, DIAS: DIAS, STOCK_M: STOCK_M, LIMITS: LIMITS, K: K };
}));
