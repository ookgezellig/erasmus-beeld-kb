// Vier beelden op elkaar, van links naar rechts: voorstudie, foto, 3D-model en 3D-print. Drie schuiven bepalen de grenzen.
// De tekenaar en de twee fotografen stonden elk op een andere plek. Het model draait daarom mee met de schuif die je gebruikt.
// Naar het drieluik van https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein. De beelden komen uit scripts/5-renders/vierluik.py.
const el = document.getElementById('vierluik'), inp = [...el.querySelectorAll('input')], namen = [...el.querySelectorAll('.naam')], rustig = matchMedia('(prefers-reduced-motion:reduce)'), eerste = el.querySelector('.model');
const START = [41, 49, 61.5], TEKENING = 12, PRINT = 7, TOTAAL = TEKENING + PRINT + 1; // model-12: de tekening, model-00: de foto, model-19: de print
let v = [...START], pak = -1, los = 0, hoek = 1, loopt = 0;
const beeld = []; beeld[TOTAAL - 1] = eerste; eerste.klaar = true;
const kiezers = [...document.querySelectorAll('.kiezer button')], keuze = [START, [100, 100, 100], [0, 100, 100], [0, 0, 100], [0, 0, 0]];
const toon = () => {
  ['--a', '--b', '--c'].forEach((n, i) => el.style.setProperty(n, v[i] + '%'));
  inp.forEach((k, i) => { k.value = Math.round(v[i]); k.setAttribute('aria-valuetext', `${Math.round(v[i])} procent`) });
  const g = [0, ...v, 100], b = el.clientWidth / 100; namen.forEach((n, i) => n.style.visibility = (g[i + 1] - g[i]) * b < n.offsetWidth + 2 ? 'hidden' : 'visible');
  kiezers.forEach((k, i) => k.setAttribute('aria-pressed', keuze[i].every((x, j) => x === v[j])));
};
const zet = (i, n) => { n = v[i] = Math.max(0, Math.min(100, n)); v = v.map((x, j) => j < i ? Math.min(x, n) : j > i ? Math.max(x, n) : n); toon() }; // de ene schuif duwt de andere voor zich uit
// hoek -1: recht van voren, zoals de tekening. 0: het standpunt van de foto. 1: het standpunt van de foto van de print
const nummer = h => h <= 0 ? Math.round(-h * TEKENING) : Math.round(h * PRINT) ? TEKENING + Math.round(h * PRINT) : 0;
let nu = eerste;
const stand = h => { hoek = h; const b = beeld[nummer(h)]; if (!b?.klaar || b === nu) return; b.style.visibility = 'visible'; nu.style.visibility = 'hidden'; nu = b };
const draai = doel => {
  cancelAnimationFrame(loopt); const van = hoek, t0 = performance.now(), duur = 550 * Math.abs(doel - van); if (rustig.matches || !duur) return stand(doel);
  const stap = t => { const q = Math.min(1, Math.max(0, (t - t0) / duur)); stand(van + (doel - van) * q * q * (3 - 2 * q)); if (q < 1) loopt = requestAnimationFrame(stap) }; loopt = requestAnimationFrame(stap);
};
let kant = 2; const gebruik = i => { if (kant !== i) { kant = i; draai(i - 1) } };
const kijker = new IntersectionObserver(l => {
  if (!l.at(-1).isIntersecting) return; kijker.disconnect();
  for (let n = TOTAAL - 2; n >= 0; n--) { const b = new Image(); b.className = 'model'; b.alt = ''; b.style.visibility = 'hidden'; b.src = `site/vierluik/model-${String(n).padStart(2, '0')}.webp`; beeld[n] = b; eerste.after(b); b.decode().then(() => { b.klaar = true; stand(hoek) }, () => { }) }
}, { rootMargin: '400px' }); kijker.observe(el);
const plek = e => { const r = el.getBoundingClientRect(); return (e.clientX - r.left) / r.width * 100 };
el.addEventListener('pointerdown', e => {
  if (e.button) return; const x = plek(e), streep = e.target.closest('.streep');
  if (streep) pak = +streep.dataset.n; else { pak = 0; v.forEach((y, i) => { const d = Math.abs(x - y), o = Math.abs(x - v[pak]); if (d < o || (d === o && x > y)) pak = i }) }
  los = streep ? x - v[pak] : 0; el.setPointerCapture(e.pointerId); if (!streep) zet(pak, x); gebruik(pak); inp[pak].focus({ preventScroll: true, focusVisible: false }); e.preventDefault();
});
el.addEventListener('pointermove', e => { if (pak >= 0 && el.hasPointerCapture(e.pointerId)) zet(pak, plek(e) - los) });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, () => pak = -1);
inp.forEach((k, i) => k.addEventListener('input', () => { zet(i, +k.value); gebruik(i) }));
kiezers.forEach((k, i) => k.onclick = () => { v = [...keuze[i]]; toon() });
// Volledig scherm. Kan de browser dat niet, zoals op een iPhone, dan vult het beeld de hele pagina
const doos = el.parentNode, knop = doos.querySelector('.volknop'), html = document.documentElement; let groot = false;
const vol = ja => { if (ja === groot) return; groot = ja; doos.classList.toggle('groot', ja); html.classList.toggle('vierluikvol', ja); const t = ja ? 'Volledig scherm sluiten' : 'Volledig scherm'; knop.title = t; knop.setAttribute('aria-label', t); toon(); if (!ja) el.scrollIntoView({ block: 'center', behavior: 'instant' }) };
knop.onclick = async () => { if (groot) { if (document.fullscreenElement) await document.exitFullscreen().catch(() => { }); return vol(false) } vol(true); try { await doos.requestFullscreen({ navigationUI: 'hide' }) } catch { } };
document.addEventListener('fullscreenchange', () => { if (groot && !document.fullscreenElement) vol(false) });
addEventListener('keydown', e => { if (e.key === 'Escape' && groot && !document.fullscreenElement) vol(false) });
toon(); addEventListener('resize', toon);
