"""Génère un carrousel Instagram 1080x1350 (JPEG) à partir d'un fichier JSON.
Usage : python3 tools/carousel.py spec.json
spec = {"slug": "dossier-sortie", "tag": "Cuisine", "cover_html": "Titre<br><em>en doré</em>",
        "cover_sub": "Sous-titre", "tips": [["Titre", "Texte"], ...], "fiche": "Nom de la fiche"}
Sortie : <slug>/<slug>_01.jpg ... (couverture, une slide par astuce, slide finale avec le lien).
Requiert : pip install playwright && playwright install chromium (ou Chrome dans /usr/bin/google-chrome)."""
import asyncio, html, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = open(os.path.join(ROOT, "tools", "style.css")).read()
e = html.escape
def page(body): return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='dots'></div>{body}</body></html>"
BRAND = "<div class='brand'>FichesPro <span>Hôtellerie</span></div>"
def slides(s):
    n = len(s["tips"])
    out = [page(f"<div class='wrap'>{BRAND}<div class='tag'>{e(s['tag'])}</div><div class='big' style='font-size:92px'>{s['cover_html']}</div><p class='sub'>{e(s['cover_sub'])}</p><div class='swipe'>Glisse →</div></div>")]
    for i, (t, b) in enumerate(s["tips"], 1):
        out.append(page(f"<div class='wrap'>{BRAND}<div class='num'>{i}/{n}</div><div style='margin-top:auto;font-size:220px;font-weight:800;color:#e9b55c;line-height:1'>{i}</div><h1 style='margin-top:10px'>{e(t)}</h1><p class='sub' style='margin-bottom:auto'>{e(b)}</p></div>"))
    out.append(page(f"<div class='wrap'>{BRAND}<div class='big' style='margin-top:140px;font-size:84px'>La fiche<br><em>{e(s['fiche'])}</em><br>est prête.</div><p class='sub'>À imprimer en A4, avec le logo de ton établissement. Plus de 20 fiches pour hôtels et restos.</p><div class='cta'><div class='u'>documentspro.pages.dev</div><div class='l'>Gratuit · Sans inscription · Lien en bio</div></div><div class='swipe'>💾 Enregistre · 📤 Partage à ton équipe</div></div>"))
    return out
async def main(path):
    s = json.load(open(path)); d = os.path.join(ROOT, s["slug"]); os.makedirs(d, exist_ok=True)
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, h in enumerate(slides(s), 1):
            await pg.set_content(h); await pg.wait_for_timeout(150)
            await pg.screenshot(path=os.path.join(d, f"{s['slug']}_{i:02d}.jpg"), type="jpeg", quality=90)
        await b.close()
    print(d)
asyncio.run(main(sys.argv[1]))
