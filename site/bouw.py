"""Maakt bouwverhaal.html uit BOUWVERHAAL.md, en zet in beide pagina's een versienummer achter stijl en script, zodat browsers geen oude kopie gebruiken. Gebruik: python site/bouw.py (nodig: pip install markdown)"""
import re, markdown, pathlib, hashlib, datetime, zoneinfo
from PIL import Image
W = pathlib.Path(__file__).resolve().parent.parent
REPO = 'https://github.com/ookgezellig/erasmus-beeld-kb/'
t = (W/'BOUWVERHAAL.md').read_text(encoding='utf-8')
t = re.sub(r'\*\*Inhoud\*\*.*?(?=^## )', '', t, flags=re.S | re.M)
slug = lambda k, _=None: re.sub(r'[^\w\- ]', '', re.sub('<.*?>', '', k).lower()).replace(' ', '-')
h = markdown.markdown(t, extensions=['tables', 'toc'], extension_configs={'toc': {'slugify': slug}})
def plaat(m):
    alt, src = m['alt'], m['src']; b, hh = Image.open(W/src).size
    staand = ' class="staand"' if hh > b * 1.2 else ''; return f'<figure{staand}><a href="{src}"><img loading="lazy" src="{src}" width="{b}" height="{hh}" alt="{alt}"></a><figcaption>{alt}</figcaption></figure>'
# een plaatje dat naar een video linkt, wordt op de site een speler
def film(m):
    b, hh = Image.open(W/m['src']).size
    return f'<figure><video controls muted playsinline preload="none" poster="{m["src"]}" width="{b}" height="{hh}" aria-label="{m["alt"]}"><source src="{m["mp4"]}" type="video/mp4"></video><figcaption>{m["alt"]}</figcaption></figure>'
h = re.sub(r'<p><a href="(?P<mp4>[^"]*[.]mp4)"><img alt="(?P<alt>[^"]*)" src="(?P<src>[^"]*)" ?/?></a></p>', film, h)
h = re.sub(r'<p><img alt="(?P<alt>[^"]*)" src="(?P<src>[^"]*)" ?/?></p>', plaat, h)
h = h.replace('<table>', '<div class="rol"><table>').replace('</table>', '</table></div>')
h = h.replace('href="bronmateriaal/fotos-olaf-janssen"', f'href="{REPO}tree/main/bronmateriaal/fotos-olaf-janssen"').replace('href="BRONNEN.md"', f'href="{REPO}blob/main/BRONNEN.md"')
koppen = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', h)
los = lambda l: ''.join(f'<p style="margin:.6em 0"><a href="#{i}">{k}</a></p>' for i, k in l); eerste = next(n for n, (_, k) in enumerate(koppen) if k[0].isdigit())
nav = los(koppen[:eerste]) + '<ol>' + ''.join(f'<li><a href="#{i}">{re.sub(r"^[0-9]+[.] ", "", k)}</a></li>' for i, k in koppen if k[0].isdigit()) + '</ol>' + los([x for x in koppen[eerste:] if not x[1][0].isdigit()])
(W/'bouwverhaal.html').write_text(f'''<!DOCTYPE html>
<html lang="nl">
<!-- Gemaakt met site/bouw.py uit BOUWVERHAAL.md. Pas dat bestand aan, niet dit. -->
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Het bouwverhaal van Erasmus in 3D</title>
<meta name="description" content="Hoe een stenen Erasmus in één dag een 3D-model werd, met alle omwegen, schetsen en tussenversies.">
<meta property="og:title" content="Het bouwverhaal van Erasmus in 3D">
<meta property="og:image" content="https://ookgezellig.github.io/erasmus-beeld-kb/delen/02-erasmus-rondom.jpg">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%232c3a34'/%3E%3Cpath d='M5 14q11-10 22 0l-3 7H8z' fill='%23dcc7a8'/%3E%3C/svg%3E">
<link rel="stylesheet" href="site/stijl.css">
</head>
<body>
<header class="kruim"><div class="maat"><a href="index.html">Terug naar Erasmus in 3D</a></div></header>
<main class="maat verhaal">
<nav aria-label="Inhoud">{nav}</nav>
<article>
{h}
</article>
</main>
<footer></footer>
</body>
</html>
''', encoding='utf-8')
print(len(koppen), 'hoofdstukken')

# Dezelfde voet (site/voet.html) op alle pagina's, met de datum van vandaag
d = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Amsterdam')).date(); MAAND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
voet = (W/'site/voet.html').read_text(encoding='utf-8').strip().replace('DATUM', f'<time datetime="{d}">{d.day} {MAAND[d.month-1]} {d.year}</time>')
for naam in ('index.html', 'bouwverhaal.html'):
    p = W/naam; s = p.read_text(encoding='utf-8')
    s = re.sub(r'"(site/(?:stijl[.]css|vierluik[.]js))(?:[?]v=\w+)?"', lambda m: f'"{m[1]}?v={hashlib.sha1((W/m[1]).read_bytes()).hexdigest()[:8]}"', s)
    s, n = re.subn(r'<footer.*?</footer>', lambda m: voet, s, flags=re.S); assert n == 1, naam
    p.write_text(s, encoding='utf-8')
