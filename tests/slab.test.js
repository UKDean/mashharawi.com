/* Slab rebar calculator engine (assets/slab/engine.js). Figures are checked
   against the published note /writing/slab-tonnage-by-area/ and by hand. */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const S = require('../assets/slab/engine.js');
const near = (a, b, tol, msg) => assert.ok(Math.abs(a - b) <= tol, `${msg}: ${a} vs ${b}`);
const mesh = (d, s) => ({ d1: d, s1: s, d2: d, s2: s });

test('kg per m2 matches the table in the note', () => {
  for (const [d, s, kg] of [[10, 15, 8.23], [12, 20, 8.88], [12, 15, 11.84], [14, 15, 16.11]]) {
    const r = S.calculate({ area: 1, meshes: [mesh(d, s)], extraPct: 0 });
    near(Math.round(r.kgPerM2 * 100) / 100, kg, 1e-9, `${d} mm @ ${s} cm`);
  }
});

test('net tonnes by area match the note (12 mm @ 15 cm)', () => {
  for (const [area, oneMesh, twoMeshes] of [[80, 0.95, 1.89], [100, 1.18, 2.37], [130, 1.54, 3.08], [200, 2.37, 4.74], [250, 2.96, 5.92], [300, 3.55, 7.10], [400, 4.74, 9.47]]) {
    const one = S.calculate({ area, meshes: [mesh(12, 15)] });
    const two = S.calculate({ area, meshes: [mesh(12, 15), mesh(12, 15)] });
    near(Math.round(one.net.t * 100) / 100, oneMesh, 1e-9, `${area} m2 one mesh`);
    near(Math.round(two.net.t * 100) / 100, twoMeshes, 1e-9, `${area} m2 two meshes`);
  }
});

test('order rounds up to whole 12 m bars per diameter, with the allowance', () => {
  // 100 m2, 12 mm @ 15 cm both ways: 2 x 100 x 100/15 = 1333.33 m net
  const r = S.calculate({ area: 100, meshes: [mesh(12, 15)], extraPct: 10 });
  assert.equal(r.byDia.length, 1);
  const row = r.byDia[0];
  near(row.netM, 1333.3333, 1e-3, 'net metres');
  near(row.orderM, 1466.6667, 1e-3, 'with 10%');
  assert.equal(row.bars, 123);                       // ceil(1466.67 / 12)
  near(row.orderKg, 123 * 12 * 0.888, 1e-9, 'order kg from whole bars (0.888 kg/m from the weight table)');
  assert.equal(r.order.bars, 123);
});

test('different diameters per direction and per mesh are kept apart', () => {
  const r = S.calculate({ area: 50, meshes: [{ d1: 12, s1: 15, d2: 10, s2: 20 }, { d1: 10, s1: 20, d2: 10, s2: 20 }], extraPct: 0 });
  assert.deepEqual(r.byDia.map((x) => x.d), [10, 12]);
  near(r.byDia.find((x) => x.d === 10).netM, 3 * 50 * 100 / 20, 1e-9, '10 mm metres');
  near(r.byDia.find((x) => x.d === 12).netM, 50 * 100 / 15, 1e-9, '12 mm metres');
});

test('exactly whole bars are not rounded up an extra bar', () => {
  // 1.2 m2 at 10 cm, one direction pair: 2 x 1.2 x 10 = 24 m = 2 bars
  const r = S.calculate({ area: 1.2, meshes: [mesh(10, 10)], extraPct: 0 });
  assert.equal(r.byDia[0].bars, 2);
});

test('bad input is reported, not calculated', () => {
  const codes = (input) => S.calculate(input).errors.map((e) => e.code);
  assert.deepEqual(codes({ area: 0, meshes: [mesh(12, 15)] }), ['area']);
  assert.deepEqual(codes({ area: 200000, meshes: [mesh(12, 15)] }), ['areaMax']);
  assert.deepEqual(codes({ area: 100, meshes: [] }), ['noMesh']);
  assert.deepEqual(codes({ area: 100, meshes: [mesh(13, 15)] }), ['dia', 'dia']);
  assert.deepEqual(codes({ area: 100, meshes: [mesh(12, 2)] }), ['spacing', 'spacing']);
  assert.deepEqual(codes({ area: 100, meshes: [mesh(12, 15)], extraPct: 80 }), ['extra']);
});
