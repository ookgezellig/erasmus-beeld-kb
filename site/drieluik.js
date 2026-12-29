// Drie beelden op elkaar: links de voorstudie, in het midden het 3D-model, rechts de foto. Twee schuiven bepalen de grenzen.
// Royer tekende recht van voren, de fotograaf stond iets opzij en hoger. Het model draait daarom mee met de schuif die je gebruikt.
// Naar het drieluik van https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein. De beelden komen uit scripts/5-renders/drieluik.py.
const N = 13, el = document.getElementById('drieluik'), inp = [...el.querySelectorAll('input')], rustig = matchMedia('(prefers-reduced-motion:reduce)'), eerste = el.querySelector('.model');
const beeld = []; beeld[N - 1] = eerste; eerste.klaar = true;
let v = [42, 60], pak = -1, los = 0, hoek = 1, loopt = 0, kant = 0;
const waar = ['voorstudie', 'foto'];
const toon = () => {
  ['--a', '--b'].forEach((n, i) => el.style.setProperty(n, v[i] + '%'));
  inp.forEach((k, i) => { k.value = Math.round(v[i]); k.setAttribute('aria-valuetext', `${Math.round(i ? 100 - v[1] : v[0])} procent ${waar[i]}`) });
  const b = el.clientWidth / 100; el.classList.toggle('geen2', (v[1] - v[0]) * b < 100); el.classList.toggle('geen1', v[0] * b < 115); el.classList.toggle('geen3', (100 - v[1]) * b < 70);
};
const zet = (i, n) => { v[i] = Math.max(0, Math.min(100, n)); if (v[0] > v[1]) v[1 - i] = v[i]; toon() }; // de ene schuif duwt de andere voor zich uit
// hoek 1: recht van voren, zoals de tekening. hoek 0: het standpunt van de foto. Alleen beelden tonen die al binnen zijn
const stand = h => { hoek = h; let n = Math.round(h * (N - 1)); while (n < N - 1 && !beeld[n]?.klaar) n++; beeld.forEach((b, i) => b.style.visibility = i === n ? 'visible' : 'hidden') };
const draai = doel => {
  cancelAnimationFrame(loopt); const van = hoek, t0 = performance.now(), duur = 650 * Math.abs(doel - van); if (rustig.matches || !duur) return stand(doel);
  const stap = t => { const q = Math.min(1, Math.max(0, (t - t0) / duur)); stand(van + (doel - van) * q * q * (3 - 2 * q)); if (q < 1) loopt = requestAnimationFrame(stap) }; loopt = requestAnimationFrame(stap);
};
const gebruik = i => { if (kant !== i) { kant = i; draai(1 - i) } };
const kijker = new IntersectionObserver(l => {
  if (!l.at(-1).isIntersecting) return; kijker.disconnect();
  for (let n = N - 2; n >= 0; n--) { const b = new Image(); b.className = 'model'; b.alt = ''; b.style.visibility = 'hidden'; b.src = `site/drieluik/model-${String(n).padStart(2, '0')}.webp`; beeld[n] = b; eerste.after(b); b.decode().then(() => { b.klaar = true; stand(hoek) }, () => { }) }
}, { rootMargin: '400px' }); kijker.observe(el);
const plek = e => { const r = el.getBoundingClientRect(); return (e.clientX - r.left) / r.width * 100 };
el.addEventListener('pointerdown', e => {
  if (e.button) return; const x = plek(e), streep = e.target.closest('.streep');
  pak = streep ? +streep.classList.contains('s2') : +(Math.abs(x - v[1]) < Math.abs(x - v[0]) || (v[0] === v[1] && x > v[0]));
  los = streep ? x - v[pak] : 0; el.setPointerCapture(e.pointerId); if (!streep) zet(pak, x); gebruik(pak); inp[pak].focus({ preventScroll: true, focusVisible: false }); e.preventDefault();
});
el.addEventListener('pointermove', e => { if (pak >= 0 && el.hasPointerCapture(e.pointerId)) zet(pak, plek(e) - los) });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, () => pak = -1);
inp.forEach((k, i) => k.addEventListener('input', () => { zet(i, +k.value); gebruik(i) }));
// Volledig scherm. Kan de browser dat niet, zoals op een iPhone, dan vult het beeld de hele pagina
const doos = el.parentNode, knop = doos.querySelector('.volknop'), html = document.documentElement; let groot = false;
const vol = ja => { if (ja === groot) return; groot = ja; doos.classList.toggle('groot', ja); html.classList.toggle('drieluikvol', ja); const t = ja ? 'Volledig scherm sluiten' : 'Volledig scherm'; knop.title = t; knop.setAttribute('aria-label', t); toon(); if (!ja) el.scrollIntoView({ block: 'center', behavior: 'instant' }) };
knop.onclick = async () => { if (groot) { if (document.fullscreenElement) await document.exitFullscreen().catch(() => { }); return vol(false) } vol(true); try { await doos.requestFullscreen({ navigationUI: 'hide' }) } catch { } };
document.addEventListener('fullscreenchange', () => { if (groot && !document.fullscreenElement) vol(false) });
addEventListener('keydown', e => { if (e.key === 'Escape' && groot && !document.fullscreenElement) vol(false) });
toon(); addEventListener('resize', toon);
