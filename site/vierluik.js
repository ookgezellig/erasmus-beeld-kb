// Vier beelden op elkaar, van links naar rechts: voorstudie, foto, 3D-model en 3D-print. Tussen elke twee lagen die aan staan zit een schuif.
// De tekenaar en de twee fotografen stonden elk op een andere plek. Het model draait daarom mee met de schuif die je gebruikt.
// Naar het drieluik van https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein. De beelden komen uit scripts/5-renders/vierluik.py.
const el = document.getElementById('vierluik'), inp = [...el.querySelectorAll('input')], namen = [...el.querySelectorAll('.naam')], rustig = matchMedia('(prefers-reduced-motion:reduce)'), eerste = el.querySelector('.model');
const TEKENING = 12, PRINT = 7, TOTAAL = TEKENING + PRINT + 1; // model-12: de tekening, model-00: de foto, model-19: de print
const BEGIN = [[], [50], [43, 57], [41, 49, 61.5]], NAAM = ['de voorstudie', 'de foto', 'het 3D-model', 'de 3D-print'], MODEL = 2;
const strepen = [...el.querySelectorAll('.streep')], vinkjes = [...document.querySelectorAll('.lagen input')], kiezers = [...document.querySelectorAll('.kiezer button')];
// aan: welke lagen zichtbaar zijn. grens: de schuiven die meedoen, elk tussen laag a en laag b. v: hun plek in procenten
let aan = [true, true, true, true], grens = [], v = [], pak = -1, los = 0, hoek = 1, loopt = 0, kant = -1;
const beeld = []; beeld[TOTAAL - 1] = eerste; eerste.klaar = true;
const toon = () => {
  // een laag die uit staat krijgt breedte nul
  const g = [0, 0, 0, 0, 100]; for (let i = 1; i < 4; i++) { const m = grens.findIndex(x => i > x.a && i <= x.b); g[i] = m >= 0 ? v[m] : i <= aan.indexOf(true) ? 0 : 100 }
  ['--a', '--b', '--c'].forEach((n, i) => el.style.setProperty(n, g[i + 1] + '%'));
  const b = el.clientWidth / 100; namen.forEach((n, i) => n.style.visibility = !aan[i] || (g[i + 1] - g[i]) * b < n.offsetWidth + 2 ? 'hidden' : 'visible');
  grens.forEach((x, m) => { const k = inp[x.b - 1]; k.value = v[m]; k.setAttribute('aria-valuetext', `${Math.round(v[m])} procent`) });
};
const zet = (m, n) => { n = Math.max(0, Math.min(100, n)); v = v.map((x, j) => j < m ? Math.min(x, n) : j > m ? Math.max(x, n) : n); toon() }; // de ene schuif duwt de andere voor zich uit
const lagen = nieuw => {
  if (!nieuw.includes(true)) return; aan = nieuw; const l = [0, 1, 2, 3].filter(i => aan[i]); grens = l.slice(1).map((b, m) => ({ a: l[m], b })); v = [...BEGIN[grens.length]]; pak = -1; kant = -1;
  [0, 1, 2].forEach(i => { const x = grens.find(x => x.b === i + 1); strepen[i].hidden = !x; inp[i].disabled = !x; if (x) inp[i].setAttribute('aria-label', `Grens tussen ${NAAM[x.a]} en ${NAAM[x.b]}`) });
  vinkjes.forEach((k, i) => { k.checked = aan[i]; k.disabled = aan[i] && l.length === 1 }); // er blijft altijd één laag over
  kiezers.forEach((k, i) => k.setAttribute('aria-pressed', i ? l.length === 1 && l[0] === i - 1 : l.length === 4)); toon();
};
// hoek -1: recht van voren, zoals de tekening. 0: het standpunt van de foto. 1: het standpunt van de foto van de print
const nummer = h => h <= 0 ? Math.round(-h * TEKENING) : Math.round(h * PRINT) ? TEKENING + Math.round(h * PRINT) : 0;
let nu = eerste;
const stand = h => { hoek = h; const b = beeld[nummer(h)]; if (!b?.klaar || b === nu) return; b.style.visibility = 'visible'; nu.style.visibility = 'hidden'; nu = b };
const draai = doel => {
  cancelAnimationFrame(loopt); const van = hoek, t0 = performance.now(), duur = 550 * Math.abs(doel - van); if (rustig.matches || !duur) return stand(doel);
  const stap = t => { const q = Math.min(1, Math.max(0, (t - t0) / duur)); stand(van + (doel - van) * q * q * (3 - 2 * q)); if (q < 1) loopt = requestAnimationFrame(stap) }; loopt = requestAnimationFrame(stap);
};
// het model neemt het standpunt aan van het beeld aan de andere kant van de schuif
const gebruik = m => { if (kant !== m) { kant = m; const { a } = grens[m]; draai(a === MODEL ? 1 : a - 1) } };
const buur = () => { const m = grens.findLastIndex(x => x.a === MODEL || x.b === MODEL); if (m >= 0) gebruik(m) };
const kijker = new IntersectionObserver(l => {
  if (!l.at(-1).isIntersecting) return; kijker.disconnect();
  for (let n = TOTAAL - 2; n >= 0; n--) { const b = new Image(); b.className = 'model'; b.alt = ''; b.style.visibility = 'hidden'; b.src = `site/vierluik/model-${String(n).padStart(2, '0')}.webp`; beeld[n] = b; eerste.after(b); b.decode().then(() => { b.klaar = true; stand(hoek) }, () => { }) }
}, { rootMargin: '400px' }); kijker.observe(el);
const plek = e => { const r = el.getBoundingClientRect(); return (e.clientX - r.left) / r.width * 100 };
el.addEventListener('pointerdown', e => {
  if (e.button || !grens.length) return; const x = plek(e), streep = e.target.closest('.streep');
  if (streep) pak = grens.findIndex(x => x.b - 1 === +streep.dataset.n); else { pak = 0; v.forEach((y, i) => { const d = Math.abs(x - y), o = Math.abs(x - v[pak]); if (d < o || (d === o && x > y)) pak = i }) }
  los = streep ? x - v[pak] : 0; el.setPointerCapture(e.pointerId); if (!streep) zet(pak, x); gebruik(pak); inp[grens[pak].b - 1].focus({ preventScroll: true, focusVisible: false }); e.preventDefault();
});
el.addEventListener('pointermove', e => { if (pak >= 0 && el.hasPointerCapture(e.pointerId)) zet(pak, plek(e) - los) });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, () => pak = -1);
inp.forEach((k, i) => k.addEventListener('input', () => { const m = grens.findIndex(x => x.b - 1 === i); if (m >= 0) { zet(m, +k.value); gebruik(m) } }));
vinkjes.forEach((k, i) => k.addEventListener('change', () => { lagen(aan.map((x, j) => j === i ? k.checked : x)); buur() }));
kiezers.forEach((k, i) => k.onclick = () => { lagen(aan.map((_, j) => !i || j === i - 1)); buur() });
// Volledig scherm. Kan de browser dat niet, zoals op een iPhone, dan vult het beeld de hele pagina
const doos = el.closest('.vierluikdoos'), knop = doos.querySelector('.volknop'), html = document.documentElement; let groot = false;
const vol = ja => { if (ja === groot) return; groot = ja; doos.classList.toggle('groot', ja); html.classList.toggle('vierluikvol', ja); const t = ja ? 'Volledig scherm sluiten' : 'Volledig scherm'; knop.title = t; knop.setAttribute('aria-label', t); toon(); if (!ja) el.scrollIntoView({ block: 'center', behavior: 'instant' }) };
knop.onclick = async () => { if (groot) { if (document.fullscreenElement) await document.exitFullscreen().catch(() => { }); return vol(false) } vol(true); try { await doos.requestFullscreen({ navigationUI: 'hide' }) } catch { } };
document.addEventListener('fullscreenchange', () => { if (groot && !document.fullscreenElement) vol(false) });
addEventListener('keydown', e => { if (e.key === 'Escape' && groot && !document.fullscreenElement) vol(false) });
lagen(aan); addEventListener('resize', toon);
