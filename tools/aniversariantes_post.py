# Gera a arte (PNG 1080x1350) e o texto dos aniversariantes do mês para postar no WhatsApp.
# uso (na raiz do repo): python3 tools/aniversariantes_post.py MES PASTA_SAIDA   (MES = 1..12)
# Lê a lista ANIVERSARIOS de calendario/index.html (só dia e mês). Precisa de playwright + google-chrome
# e das fontes em /tmp/fonts (cd /tmp/fonts && npm i @fontsource/big-shoulders-display @fontsource/figtree).
import asyncio, base64, html, json, os, re, sys
from playwright.async_api import async_playwright

MES = int(sys.argv[1]); OUT = sys.argv[2] if len(sys.argv) > 2 else "prints"
os.makedirs(OUT, exist_ok=True)
MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
src = open("calendario/index.html", encoding="utf-8").read()
lista = json.loads(re.search(r"const ANIVERSARIOS = (\[.*?\]);", src, re.S).group(1))
mm = f"{MES:02d}"
lista = sorted([a for a in lista if a["dia"][:2] == mm], key=lambda a: a["dia"])
nome_mes = MESES[MES - 1]

def curto(n):  # primeiro + último nome
    p = n.split()
    if len(p) <= 2: return n
    if p[0].lower() in ("joão", "josé", "ana", "maria", "luis", "luiz", "paulo") and p[1].lower() not in ("de", "da", "do", "dos", "das"):
        return p[0] + " " + p[1]
    return p[0] + " " + p[-1]

logo = base64.b64encode(open("logo.png", "rb").read()).decode()
F = "/tmp/fonts/node_modules/@fontsource"
CSS = "".join(f"@font-face{{font-family:'BSD';font-weight:{w};src:url(file://{F}/big-shoulders-display/files/big-shoulders-display-latin-{w}-normal.woff2)}}" for w in (600, 800, 900))
CSS += "".join(f"@font-face{{font-family:'Figtree';font-weight:{w};src:url(file://{F}/figtree/files/figtree-latin-{w}-normal.woff2)}}" for w in (400, 500, 600, 700))

n = len(lista)
tam = 46 if n <= 6 else 38 if n <= 9 else 30
linhas = "".join(
    f'<div class="l"><div class="d"><b>{a["dia"][3:]}</b><span>{nome_mes[:3].upper()}</span></div>'
    f'<div class="n">{html.escape(curto(a["nome"]))}{"<i>" + a["papel"] + "</i>" if a.get("papel") else ""}</div></div>'
    for a in lista) or '<div class="vazio">Nenhum aniversariante neste mês.</div>'

PAGE = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;display:flex;flex-direction:column;font-family:Figtree,sans-serif;color:#fff;overflow:hidden;
 background:radial-gradient(circle at 85% 8%,#2b3f9e 0,transparent 45%),radial-gradient(circle at 10% 95%,#7a1630 0,transparent 40%),#0b1636}}
.conf{{position:absolute;inset:0;pointer-events:none;z-index:0}} body>*:not(.conf){{position:relative;z-index:1}}
.top{{display:flex;align-items:center;gap:28px;padding:70px 80px 0}}
.logo{{width:130px;height:130px;border-radius:28px;background:#fff;display:grid;place-items:center;box-shadow:0 10px 30px #0006}}
.logo img{{width:116px}}
.kick{{font-weight:700;letter-spacing:.18em;font-size:26px;color:#ffb627}}
.kick2{{font-size:24px;color:#aab6e8;margin-top:6px}}
h1{{font-family:BSD;font-weight:900;font-size:128px;line-height:.92;padding:50px 80px 0;text-transform:uppercase}}
h1 small{{display:block;font-size:84px;color:#ffb627}}
.lista{{flex:1;justify-content:center;margin:30px 80px 0;display:flex;flex-direction:column;gap:{max(14, 40 - 3 * n)}px}}
.l{{display:flex;align-items:center;gap:30px;background:#ffffff10;border:1px solid #ffffff22;border-radius:26px;padding:12px 24px}}
.d{{width:{tam*1.9:.0f}px;height:{tam*1.9:.0f}px;border-radius:20px;background:#ffb627;color:#0b1636;display:flex;flex-direction:column;align-items:center;justify-content:center;flex:none}}
.d b{{font-family:BSD;font-weight:900;font-size:{tam*1.15:.0f}px;line-height:.9}}
.d span{{font-weight:700;font-size:{tam*.38:.0f}px;letter-spacing:.1em}}
.n{{font-weight:700;font-size:{tam}px;display:flex;align-items:center;gap:18px}}
.n i{{font-style:normal;font-size:{tam*.5:.0f}px;font-weight:700;background:#e63950;padding:6px 14px;border-radius:999px;letter-spacing:.08em}}
.vazio{{font-size:40px;color:#aab6e8}}
.rod{{padding:0 80px 70px;font-size:32px;font-weight:600;line-height:1.35}}
.rod em{{font-style:normal;color:#ffb627}}
</style></head><body>
<svg class="conf" viewBox="0 0 1080 1350">{''.join(f'<rect x="{620+(i*137)%440 if i%2 else (i*131)%1060}" y="{(i*89)%300+20 if i%2 else 1270+(i*53)%60}" width="14" height="26" rx="4" fill="{["#ffb627","#e63950","#3fd0a0","#6f8cff"][i%4]}" transform="rotate({(i*47)%180} {620+(i*137)%440 if i%2 else (i*131)%1060} {(i*89)%300+20 if i%2 else 1270+(i*53)%60})" opacity=".75"/>' for i in range(26))}</svg>
<div class="top"><div class="logo"><img src="data:image/png;base64,{logo}"></div>
<div><div class="kick">🎂 TIME DV CAMPINAS</div><div class="kick2">Direcional Vendas</div></div></div>
<h1>Aniversariantes<small>de {nome_mes}</small></h1>
<div class="lista">{linhas}</div>
<div class="rod">Parabéns! Que o novo ciclo venha cheio de saúde, conquistas e <em>muitas vendas</em>! 🎉</div>
</body></html>"""

async def main():
    async with async_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        tmp = os.path.abspath(f"{OUT}/_aniv.html"); open(tmp, "w", encoding="utf-8").write(PAGE)
        await pg.goto("file://" + tmp); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(400)
        await pg.screenshot(path=f"{OUT}/aniversariantes-{mm}.png")
        os.remove(tmp); await b.close()
asyncio.run(main())

txt = f"🎂 *Aniversariantes de {nome_mes}* – Time DV Campinas\n\n" + "\n".join(
    f"🎉 {a['dia'][3:]}/{mm} – {curto(a['nome'])}" + (f" ({a['papel']})" if a.get("papel") else "") for a in lista
) + "\n\nParabéns! Que o novo ciclo venha cheio de saúde, conquistas e muitas vendas! 🥳"
open(f"{OUT}/aniversariantes-{mm}.txt", "w", encoding="utf-8").write(txt)
print(txt)
