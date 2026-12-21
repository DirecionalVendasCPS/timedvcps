# Atualiza gestao/index.html (Gestão Semanal dos GVs) com a aba "Novembro/26" e a aba "Calc_Data"
# da planilha "BURDIM - Gestão Semanal - GVs - CAMPINAS".
# uso (na raiz do repo): python3 tools/gestao_atualizar.py "DD/MM HH:MM" mes.txt < calc.txt
#   mes.txt  = get_page_text de .../gviz/tq?tqx=out:html&sheet=Novembro/26
#   calc.txt = get_page_text de .../gviz/tq?tqx=out:html&sheet=Calc_Data
# - Realizado: bloco "Realizado Semanal" da aba do mês (Novembro/26, Dezembro/26…). As semanas do mês vêm de SEMANAS_ATUAL da página.
#   6 semanas + % + 2 totais, depois 6 semanas de vendas). Usa as 5 primeiras semanas (01/11 a 29/11).
# - Regra do usuário: as vendas migradas de meses anteriores (lançadas em 10/11) NÃO contam: 10 da Mada e 2 do Bruno, semana 08/11.
# - Tendência: semanas de novembro da Calc_Data (OPs AG VIS PAS VN), com a mesma regra das vendas migradas na semana 08/11.
# - Empreendimentos e origens: contagens da Calc_Data (só as que têm venda).
import re, sys, json
sys.path.insert(0, 'tools'); from comum import *
P = 'gestao/index.html'
MIG = {"Mada": 10, "Bruno": 2}  # vendas de 10/11 migradas de meses anteriores (aba Vendas: Mada 10, Bruno 2)
NOME = {"Icaro": "Ícaro", "Debora": "Débora"}
GRS = ("Takeashi", "Patricia", "Gustavo", "Bruna")
mes = open(sys.argv[2], encoding='utf-8').read()
calc = sys.stdin.read()
s = open(P, encoding='utf-8').read()
SEM = json.loads(re.search(r'const SEMANAS_ATUAL = (\[.*?\]);', s).group(1))  # semanas do mês atual (da página)
MES_ATUAL = re.search(r'const MES_ATUAL = "([^"]+)";', s).group(1)
if MES_ATUAL != '2026-11': MIG = {}  # vendas migradas: só a regra de novembro
m = re.search(r'const DADOS = (\{.*?\});\n', s)
D = json.loads(m.group(1))

import os, unicodedata, datetime as _dt
def _sem_norm(x): return unicodedata.normalize('NFD', x).encode('ascii', 'ignore').decode().lower()
VNS = None
if os.path.exists('tools/vn_semanas.json'):
    VNS = {}
    for _v in json.load(open('tools/vn_semanas.json')):
        if _v['mes'] != MES_ATUAL: continue
        _d = _dt.datetime.strptime(_v['dia'], '%d/%m/%Y').date(); _dom = (_d - _dt.timedelta(days=(_d.weekday() + 1) % 7)).isoformat()
        _k = (_sem_norm(_v['gv']), _dom); VNS[_k] = VNS.get(_k, 0) + 1
bloco = mes.split("Realizado Semanal", 1)[1].split("Meta GRs", 1)[0]
real, tot = [], {k: 0 for k in ("ops", "ag", "vis", "pas", "vn")}
for l in bloco.splitlines():
    t = l.split()
    gi = next((i for i, x in enumerate(t) if x in GRS and i > 0), None)
    if gi is None: continue
    gv = NOME.get(t[gi - 1], t[gi - 1]); gr = t[gi]; v = t[gi + 1:]
    if gr in ("Takeashi", "Gustavo") and MES_ATUAL >= "2026-12": gr = "Bruna"  # 11/12: GR Bruna desde 08/12
    g, i = {}, 0
    for k in ("ops", "ag", "vis", "pas"):
        g[k] = [int(x) for x in v[i:i + 6]]; i += 9
    g["vn"] = [int(x) for x in v[i:i + 6]]
    g["vn"][1] = max(0, g["vn"][1] - MIG.get(gv, 0))
    if VNS is not None:  # 21/12: VN da semana vem das vendas do contador (a aba do mês não tem VN preenchido)
        g["vn"] = [VNS.get((_sem_norm(gv), SEM[w]), 0) for w in range(len(SEM))] + [0] * max(0, 6 - len(SEM))
    for w in range(len(SEM)):
        real.append({"gv": gv, "gr": gr, "semana": SEM[w], **{k: g[k][w] for k in g}})
    for k in g: tot[k] += sum(g[k])
if len(real) < len(SEM) * 5: sys.exit("realizado: poucas linhas lidas (%d) — nada mudado" % len(real))
gvs_meta = {x["gv"] for x in D["metas"]}
novos = {r["gv"] for r in real} - gvs_meta
if novos: print("GVs na planilha sem meta na página (ignorados):", novos)
D["realizado"] = [r for r in real if r["gv"] in gvs_meta]

T = {t["semana"]: t for t in D["tendencia"]}
for mm in re.finditer(r'^(\d\d)/(\d\d) (\d+) (\d+) (\d+) (\d+) (\d+) ', calc, re.M):
    sem = "2026-%s-%s" % (mm.group(2), mm.group(1))
    ops, ag, vis, pas, vn = map(int, mm.groups()[2:])
    if sem == "2026-11-08": vn = max(0, vn - sum({"Mada": 10, "Bruno": 2}.values()))
    if (sem in SEM or sem in T) and (ops or ag or vis or pas or vn or sem in T):
        T[sem] = {"semana": sem, "ops": ops, "ag": ag, "vis": vis, "pas": pas, "vn": vn}
# 21/12: semanas do mês atual na tendência = mesmos números do "semana a semana" (aba do mês), menos a 1ª semana se ela
# começa no mês anterior (essa fica com o valor do calc/mês anterior, que tem a semana inteira)
for _w, _sem in enumerate(SEM):
    if _sem[:7] != MES_ATUAL or _sem not in T and not any(r["semana"] == _sem for r in real): continue
    _tot = {k: sum(r[k] for r in D["realizado"] if r["semana"] == _sem) for k in ("ops", "ag", "vis", "pas")}
    if any(_tot.values()) or _sem in T: T[_sem] = {"semana": _sem, **_tot, "vn": T.get(_sem, {}).get("vn", 0)}
if VNS is not None:
    for _sem in SEM:
        if _sem in T and _sem[:7] == MES_ATUAL: T[_sem]["vn"] = sum(n for (g_, w_), n in VNS.items() if w_ == _sem)
hoje_sem = max(x for x in T if any(T[x][k] for k in ("ops", "vis", "pas")))
D["tendencia"] = sorted((T[x] for x in T if x <= hoje_sem), key=lambda t: t["semana"])[-6:]

EMP = ["Alta Vista Mangará", "Cores da Mata Mangará", "Seleto Amoreiras", "Rise Parque Prado", "Casa Prado Residencial Riva",
       "Compra e Venda de Bens Imóveis III - SP"]
ORI = ["WhatsApp", "Oferta do corretor", "Stand", "Lead ADS", "DV ON", "Indica mais", "Book", "Cadastre-se", "Portal Vertical"]
def contar(nomes):
    out = []
    for n in nomes:
        mm = re.search(re.escape(n) + r' (\d+) [0-9,]+', calc)
        if mm and int(mm.group(1)) > 0: out.append((n, int(mm.group(1))))
    return out
e, o = contar(EMP), contar(ORI)
if e: D["empreendimentos"] = [{"empreendimento": n, "vendas": v} for n, v in e]
if o: D["origens"] = [{"origem": n, "vendas": v} for n, v in o]

s = s[:m.start(1)] + json.dumps(D, ensure_ascii=False) + s[m.end(1):]
s = re.sub(r'const ATUALIZADO = "[^"]*";', 'const ATUALIZADO = "%s";' % agora().strftime('%d/%m às %H:%M'), s)
s = re.sub(r'const REFRESH = "[^"]*";', 'const REFRESH = "%s";' % (sys.argv[1] if len(sys.argv[1].split('/')) > 2 else sys.argv[1].split(' ')[0] + '/' + agora().strftime('%Y') + ' ' + sys.argv[1].split(' ')[1]), s)
open(P, 'w', encoding='utf-8').write(s)
print("realizado (sem as vendas migradas):", tot if False else {k: sum(r[k] for r in D["realizado"]) for k in tot})
print("tendência:", [(t["semana"], t["ops"], t["vn"]) for t in D["tendencia"]])
print("empreendimentos:", e, "| origens:", o)
