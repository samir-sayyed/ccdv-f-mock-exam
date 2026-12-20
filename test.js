// node test.js  (run after build.py)
const A = require('node:assert/strict'), fs = require('node:fs'), C = require('./exam.js');
const D = JSON.parse(fs.readFileSync(__dirname + '/index.html', 'utf8').match(/id="data">(.*?)<\/script>/s)[1]);
for (const [f, qs] of Object.entries(D.forms)) {
  A.equal(qs.length, 70); A.equal(new Set(qs.map(q => q.id)).size, 70);
  const key = Object.fromEntries(qs.map(q => [q.id, C.right(q)]));
  A.equal(C.byDomain(qs, key).reduce((n, d) => n + d.ok, 0), 70);
  A.equal(C.byDomain(qs, {}).reduce((n, d) => n + d.ok, 0), 0);
  const two = qs.find(q => q.select === 2), one = qs.find(q => q.select === 1), r = C.right(two), w = two.options.findIndex(o => !o.ok);
  A.equal(C.correct(two, [...r].reverse()), true); A.equal(C.correct(two, [r[0]]), false); A.equal(C.correct(two, [r[0], r[0]]), false); A.equal(C.correct(two, [r[0], w]), false);
  A.deepEqual(C.toggle(two, r, w), r); A.deepEqual(C.toggle(two, r, r[0]), [r[1]]); A.deepEqual(C.toggle(one, [0], 1), [1]);
  const s = { start: 1, deadline: 7200001, at: 0, ans: key, flag: [], end: 0 };
  A.equal(C.valid(s, qs), true); A.equal(C.valid({ ...s, at: 70 }, qs), false); A.equal(C.valid({ ...s, ans: { X1: [0] } }, qs), false); A.equal(C.valid({ ...s, ans: { [one.id]: [9] } }, qs), false); A.equal(C.valid(null, qs), false);
  A.equal(C.left(s, 1), 7200); A.equal(C.left(s, 9e9), 0);
  const p = C.pause(s, 3600001), back = C.resume(p, 9000001);
  A.equal(C.left(p, 9e9), 3600); A.equal(C.pause(p, 5e6).paused, 3600001); A.equal(C.left(back, 9000001), 3600); A.equal(back.paused, 0); A.equal(C.left(C.resume(p, 5), 5), 3600);
  A.equal(9000001 - back.start, 3600000); A.deepEqual(back.ans, key); A.equal(C.valid(p, qs), true); A.equal(C.valid({ ...s, paused: 'x' }, qs), false);
  console.log(`Form ${f}: pass`);
}
