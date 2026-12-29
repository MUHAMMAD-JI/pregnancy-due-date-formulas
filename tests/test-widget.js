// Tests for embed/due-date-widget.html: extracts the inline script and checks the math
// against the published obstetric-dating.js module and the README worked examples.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'embed', 'due-date-widget.html'), 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.strictEqual(scripts.length, 1, 'one inline script');
const sandbox = { module: { exports: {} }, console };
vm.createContext(sandbox);
vm.runInContext(scripts[0][1], sandbox);
const w = sandbox.module.exports;
const ref = require(path.join(__dirname, '..', 'obstetric-dating.js'));

function eq(a, e, label) { assert.strictEqual(a, e, label + ': got ' + a + ' expected ' + e); }

// Self-contained: no external scripts, stylesheets, fonts or images
assert.ok(!/<script[^>]+src=/i.test(html), 'no external script');
assert.ok(!/<link[^>]+stylesheet/i.test(html), 'no external stylesheet');
assert.ok(!/@import|url\(/i.test(html), 'no css imports');
assert.ok(/estimate only, not medical advice/i.test(html), 'disclaimer present');

// README worked examples
eq(w.iso(w.eddFromLmp('2026-01-01', 28).edd), '2026-10-08', 'LMP 28');
eq(w.iso(w.eddFromLmp('2026-01-01', 32).edd), '2026-10-12', 'LMP 32');
eq(w.iso(w.eddFromConception('2026-01-15').edd), '2026-10-08', 'conception + 266');
eq(w.iso(w.eddFromIvfTransfer('2026-02-01', 5).edd), '2026-10-20', 'IVF day 5');
eq(w.iso(w.eddFromIvfTransfer('2026-02-01', 3).edd), '2026-10-22', 'IVF day 3');

// Cross-check against the published module
for (let cycle = 20; cycle <= 45; cycle++) {
  for (const d of ['2024-02-29', '2026-06-15', '2025-12-31']) {
    eq(w.iso(w.eddFromLmp(d, cycle).edd), ref.iso(ref.eddFromLmp(d, cycle)), 'cycle ' + cycle + ' ' + d);
  }
}
for (const d of ['2024-02-29', '2026-01-15', '2026-09-30']) {
  eq(w.iso(w.eddFromConception(d).edd), ref.iso(ref.eddFromConception(d)), 'conception ' + d);
  eq(w.iso(w.eddFromIvfTransfer(d, 3).edd), ref.iso(ref.eddFromIvfTransfer(d, 3)), 'ivf3 ' + d);
  eq(w.iso(w.eddFromIvfTransfer(d, 5).edd), ref.iso(ref.eddFromIvfTransfer(d, 5)), 'ivf5 ' + d);
}

// Gestational age
const lmp = w.eddFromLmp('2026-01-01', 28);
eq(w.gestationalAge(lmp.edd, w.parseISODate('2026-01-01')).label, '0w0d', 'ga at lmp');
eq(w.gestationalAge(lmp.edd, w.parseISODate('2026-10-08')).label, '40w0d', 'ga at edd');
eq(w.gestationalAge(lmp.edd, w.parseISODate('2026-03-12')).label, '10w0d', 'ga 10w0d');
eq(w.gestationalAge(w.eddFromConception('2026-01-15').edd, w.parseISODate('2026-01-15')).label, '2w0d', 'ga on conception');
eq(w.gestationalAge(w.eddFromIvfTransfer('2026-01-12', 3).edd, w.parseISODate('2026-01-12')).label, '2w3d', 'ga day 3 transfer');
eq(w.gestationalAge(w.eddFromIvfTransfer('2026-02-03', 5).edd, w.parseISODate('2026-02-03')).label, '2w5d', 'ga day 5 transfer');
eq(w.gestationalAge(lmp.edd, w.addDays(w.parseISODate('2026-01-01'), 14 * 7)).trimester, 2, '14w0d T2');
eq(w.gestationalAge(lmp.edd, w.addDays(w.parseISODate('2026-01-01'), 28 * 7)).trimester, 3, '28w0d T3');

// Validation
assert.throws(() => w.eddFromLmp('2026-02-30', 28));
assert.throws(() => w.eddFromLmp('2026-01-01', 19));
assert.throws(() => w.eddFromConception(''));
assert.throws(() => w.eddFromIvfTransfer('2026-01-01', 4));

console.log('All widget math and self-containment checks passed');
