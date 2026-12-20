// Pure exam logic, tested by test.js. The page code below runs only in a browser.
const Core = {
  right: q => q.options.flatMap((o, i) => o.ok ? [i] : []),
  correct: (q, a) => a?.length === q.select && a.every(i => q.options[i]?.ok === 1) && new Set(a).size === a.length,
  toggle(q, a = [], i) {
    if (q.select === 1) return [i];
    if (a.includes(i)) return a.filter(x => x !== i);
    return a.length < q.select ? [...a, i].sort() : a;
  },
  left: (s, now = Date.now()) => Math.max(0, Math.ceil((s.deadline - (s.paused || now)) / 1000)),
  pause: (s, now = Date.now()) => ({ ...s, paused: s.paused || now }),
  resume(s, now = Date.now()) { // moving both ends keeps the break out of the time left and the time used
    const gap = s.paused ? now - s.paused : 0;
    return { ...s, start: s.start + gap, deadline: s.deadline + gap, paused: 0 };
  },
  valid: (s, qs) => !!s && Number.isFinite(s.start) && s.deadline > s.start && (!s.paused || Number.isFinite(s.paused)) && qs[s.at] !== undefined && !!s.ans && Array.isArray(s.flag)
    && Object.entries(s.ans).every(([id, a]) => { const q = qs.find(x => x.id === id); return q && Array.isArray(a) && a.length <= q.select && a.every(i => q.options[i]); }),
  byDomain: (qs, ans) => Array.from({ length: 8 }, (_, d) => {
    const list = qs.filter(q => q.domain === d + 1);
    return { n: list.length, ok: list.filter(q => Core.correct(q, ans[q.id])).length };
  }),
};
if (typeof module !== 'undefined') module.exports = Core;
if (typeof document !== 'undefined') {
  const D = JSON.parse(document.getElementById('data').textContent);
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
  const fmt = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
  const L = i => 'ABCDE'[i], mmss = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
  const skillName = k => D.domains[k[0] - 1].skills[k[2] - 1];
  const store = {
    key: f => `ccdvf-mock-${f}-${D.versions[f]}`,
    get(f) { try { const s = JSON.parse(localStorage.getItem(this.key(f))); return Core.valid(s, D.forms[f]) ? s : null; } catch { return null; } },
    set(f, s) { try { s ? localStorage.setItem(this.key(f), JSON.stringify(s)) : localStorage.removeItem(this.key(f)); return true; } catch { return false; } },
  };
  let form = null, qs = [], S = null, show = 'wrong', onlyDomain = 0;
  const answered = q => (S.ans[q.id] || []).length === q.select;
  const save = () => { $('saved').hidden = store.set(form, S); };

  function view(id) {
    for (const v of ['home', 'sit', 'check', 'paused', 'result']) $(v).hidden = v !== id;
    $('bar').hidden = id !== 'sit' && id !== 'check';
    document.body.classList.toggle('testing', id === 'sit' || id === 'check');
    scrollTo(0, 0);
  }
  function home() {
    S = null;
    $('forms').innerHTML = Object.keys(D.forms).map(f => {
      const s = store.get(f), n = D.forms[f].length;
      const note = !s ? 'Not started' : s.end ? `Last score ${D.forms[f].filter(q => Core.correct(q, s.ans[q.id])).length} of ${n}`
        : Core.left(s) ? `${s.paused ? 'Paused' : 'In progress'}, ${mmss(Core.left(s))} left` : 'Time is up, ready to mark';
      return `<button class="form" data-open="${f}"><b>Form ${f}</b><span>${note}</span><i>${!s ? 'Start the 120 minutes' : s.end ? 'See the results' : 'Resume'}</i></button>`;
    }).join('');
    view('home');
  }
  function open(f) {
    form = f; qs = D.forms[f]; S = store.get(f);
    if (!S) { const now = Date.now(); S = { start: now, deadline: now + D.minutes * 60000, at: 0, ans: {}, flag: [], end: 0 }; save(); }
    if (S.end) return results();
    if (S.paused) { S = Core.resume(S); save(); }
    Core.left(S) ? question() : finish();
  }
  function tick() {
    if (!S || S.end || S.paused) return;
    const s = Core.left(S);
    $('clock').textContent = mmss(s);
    $('clock').classList.toggle('low', s <= 600);
    if (!s) finish();
  }
  function cells() {
    return qs.map((q, i) => `<button data-go="${i}" class="${answered(q) ? 'done' : ''} ${S.flag.includes(q.id) ? 'flag' : ''}" ${i === S.at ? 'aria-current="true"' : ''} aria-label="Question ${i + 1}, ${answered(q) ? 'answered' : 'not answered'}${S.flag.includes(q.id) ? ', flagged' : ''}">${i + 1}</button>`).join('');
  }
  function question() {
    const q = qs[S.at], a = S.ans[q.id] || [];
    view('sit');
    $('where').textContent = `Question ${S.at + 1} of ${qs.length}`;
    $('stem').innerHTML = fmt(q.stem);
    $('code').hidden = !q.code; $('code').textContent = q.code || '';
    $('pick').textContent = q.select === 1 ? 'Select one response.' : 'Select two responses.';
    $('opts').innerHTML = q.options.map((o, i) => `<label><input id="o${i}" type="${q.select === 1 ? 'radio' : 'checkbox'}" name="o" value="${i}" ${a.includes(i) ? 'checked' : ''}><b>${L(i)}</b><span>${fmt(o.t)}</span></label>`).join('');
    const f = S.flag.includes(q.id);
    $('flag').textContent = f ? 'Remove flag' : 'Flag for review'; $('flag').setAttribute('aria-pressed', f);
    $('prev').disabled = !S.at; $('next').textContent = S.at === qs.length - 1 ? 'Review answers' : 'Next';
    $('grid').innerHTML = cells(); tick();
  }
  function go(i) { S.at = i; save(); question(); $('stem').focus({ preventScroll: true }); }
  function check() {
    const open = qs.filter(q => !answered(q)).length;
    view('check');
    $('where').textContent = 'Review';
    $('left').textContent = `${qs.length - open} answered, ${open} open, ${S.flag.length} flagged. Select a number to go back to it. After you submit, the answers are shown and the sitting is closed.`;
    $('grid2').innerHTML = cells(); $('sure').hidden = true; $('submit').hidden = false;
  }
  function pause() {
    if (!Core.left(S)) return finish();
    S = Core.pause(S); save();
    view('paused');
    $('pausedLeft').textContent = `Form ${form}, question ${S.at + 1} of ${qs.length}. You have ${mmss(Core.left(S))} left, and the clock has stopped.`;
    $('resume').focus();
  }
  function finish() { if (!S || S.end) return; S.end = Math.min(Date.now(), S.deadline); save(); results(); }
  function results() {
    const ok = qs.filter(q => Core.correct(q, S.ans[q.id])).length, used = Math.round((S.end - S.start) / 1000);
    view('result');
    $('score').textContent = `${ok} of ${qs.length}`;
    $('scoreNote').textContent = `Form ${form}, ${Math.round(ok / qs.length * 100)}% correct in ${Math.floor(used / 60)} min ${used % 60} s. ${ok / qs.length >= .8 ? 'This is a comfortable margin on hard practice items.' : ok / qs.length >= .7 ? 'You are close. Repair the two weakest domains before you book.' : 'Study the weakest domains first, then sit another form.'} The official pass mark is 720 on a scale of 100 to 1,000. Anthropic does not publish how raw marks convert to that scale, so this is not a pass prediction.`;
    $('doms').innerHTML = Core.byDomain(qs, S.ans).map((r, i) => ({ ...r, i, p: r.ok / r.n })).sort((a, b) => a.p - b.p)
      .map(r => `<button data-dom="${r.i + 1}" aria-pressed="${onlyDomain === r.i + 1}"><span>${D.domains[r.i].name}</span><em>${r.ok} of ${r.n}</em><u><s style="width:${r.p * 100}%"></s></u></button>`).join('');
    list();
  }
  function list() {
    const rows = qs.map((q, i) => ({ q, i, good: Core.correct(q, S.ans[q.id]) }))
      .filter(r => (show === 'all' || (show === 'wrong' ? !r.good : S.flag.includes(r.q.id))) && (!onlyDomain || r.q.domain === onlyDomain));
    for (const b of document.querySelectorAll('[data-show]')) b.setAttribute('aria-pressed', b.dataset.show === show);
    for (const b of document.querySelectorAll('[data-dom]')) b.setAttribute('aria-pressed', +b.dataset.dom === onlyDomain);
    $('count').textContent = `${rows.length} question${rows.length === 1 ? '' : 's'}${onlyDomain ? ' in ' + D.domains[onlyDomain - 1].name : ''}`;
    $('answers').innerHTML = rows.map(({ q, i, good }) => {
      const a = S.ans[q.id] || [];
      return `<details><summary><b class="${good ? 'ok' : 'no'}">${good ? 'Right' : 'Wrong'}</b><span>${i + 1}. ${esc(q.title)}<small>${esc(D.domains[q.domain - 1].name)}: ${esc(skillName(q.skill))}</small></span></summary>
<p>${fmt(q.stem)}</p>${q.code ? `<pre>${esc(q.code)}</pre>` : ''}<p class="clue"><b>The deciding clue.</b> ${fmt(q.clue)}</p>
<ol>${q.options.map((o, j) => `<li class="${o.ok ? 'key' : ''}"><b>${L(j)}. ${o.ok ? 'Correct' : 'Not the best'}${a.includes(j) ? ' (your answer)' : ''}</b><p>${fmt(o.t)}</p><p class="why">${fmt(o.why)}</p></li>`).join('')}</ol>
<p>Read: ${q.src.map(s => `<a href="${esc(D.sources[s][1])}">${esc(D.sources[s][0])}</a>`).join(', ')}</p></details>`;
    }).join('') || '<p>No questions match this filter.</p>';
  }
  function summary() {
    const miss = qs.filter(q => !Core.correct(q, S.ans[q.id]));
    return [`CCDV-F mock, Form ${form}: ${qs.length - miss.length} of ${qs.length}`,
      ...Core.byDomain(qs, S.ans).map((r, i) => `${D.domains[i].name}: ${r.ok} of ${r.n}`), '', 'Missed:',
      ...miss.map(q => `- ${q.id} ${q.title} (${skillName(q.skill)}); I chose ${(S.ans[q.id] || []).map(L).join(', ') || 'nothing'}, key ${Core.right(q).map(L).join(', ')}`)].join('\n');
  }

  document.addEventListener('click', async e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.open) return open(b.dataset.open);
    if (b.dataset.go) return go(+b.dataset.go);
    if (b.dataset.show) { show = b.dataset.show; return list(); }
    if (b.dataset.dom) { onlyDomain = onlyDomain === +b.dataset.dom ? 0 : +b.dataset.dom; return list(); }
    ({
      prev: () => go(S.at - 1),
      next: () => S.at === qs.length - 1 ? check() : go(S.at + 1),
      review: check, pause, resume: () => open(form), home3: home, back: () => question(), home1: home, home2: home,
      flag() { const id = qs[S.at].id; S.flag = S.flag.includes(id) ? S.flag.filter(x => x !== id) : [...S.flag, id]; save(); question(); },
      submit() { $('submit').hidden = true; $('sure').hidden = false; $('yes').focus(); }, yes: finish, no: check,
      again() { $('again').hidden = true; $('againSure').hidden = false; }, againNo() { $('again').hidden = false; $('againSure').hidden = true; },
      againYes() { store.set(form, null); $('again').hidden = false; $('againSure').hidden = true; show = 'wrong'; onlyDomain = 0; home(); },
      async copy() { try { await navigator.clipboard.writeText(summary()); $('copy').textContent = 'Copied'; } catch { $('copy').textContent = 'Copy was blocked'; } setTimeout(() => $('copy').textContent = 'Copy my results', 2000); },
    })[b.id]?.();
  });
  $('opts').addEventListener('change', e => {
    const q = qs[S.at], i = +e.target.value, a = Core.toggle(q, S.ans[q.id], i);
    S.ans[q.id] = a; save();
    for (const x of $('opts').querySelectorAll('input')) x.checked = a.includes(+x.value);
    $('pick').textContent = q.select === 1 ? 'Select one response.' : `Select two responses. ${a.length} selected${a.length === 2 ? '. Clear one to change it.' : '.'}`;
    $('grid').innerHTML = cells();
  });
  document.addEventListener('keydown', e => {
    if ($('sit').hidden || e.metaKey || e.ctrlKey || e.altKey) return;
    const i = 'abcde'.indexOf(e.key.toLowerCase());
    if (i >= 0 && $('o' + i)) $('o' + i).click();
    else if (e.key === 'ArrowRight' && e.target.type !== 'radio') $('next').click();
    else if (e.key === 'ArrowLeft' && e.target.type !== 'radio' && S.at) $('prev').click();
  });
  $('sheet').innerHTML = D.domains.map((d, i) => `<li style="flex:${d.items} 1 0"><b>${d.weight}%</b><span>${esc(d.name)}</span><i>${'<u></u>'.repeat(d.items)}</i></li>`).join('');
  $('skills').innerHTML = D.domains.map(d => `<tr><td>${esc(d.name)}</td><td>${d.weight}%</td><td>${d.items}</td><td>${d.skills.map(esc).join('; ')}</td></tr>`).join('');
  setInterval(tick, 1000);
  home();
  const live = Object.keys(D.forms).find(f => { const s = store.get(f); return s && !s.end && !s.paused; });
  if (live) open(live); // a reload returns to the open sitting; its clock has kept running. A paused one waits on the first screen
}
