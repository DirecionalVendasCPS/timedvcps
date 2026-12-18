#!/usr/bin/env python3
"""Tira do site o nome de corretores inativos, mantendo os números.

Pedido do usuário em 15/12/2026: "limpar a base do site dos corretores inativos,
deixar apenas corretores ATIVOS" -> opção escolhida: tirar o nome e manter os números.

Cada ex-corretor vira um rótulo próprio "Ex-corretor N" (estável, guardado em
tools/ex_corretores.json), assim contagens por pessoa e totais não mudam.

- tools/ativos.txt: nomes da BaseAtivos!A (atualizar na checagem diária das 02:05).
- Nomes novos de inativos são descobertos no campo corretor de pastas/dados.js,
  no "nome" das vendas e nas chaves de dias/listas das páginas; também dá para
  incluir à mão em tools/ex_corretores.json.
- Apelidos de inativos nas listas do corujão ficam em APELIDOS.
- gestao/index.html e calendario/index.html não entram (nomes de GVs/GRs/equipe).

Roda sozinho dentro do carimbo.py (toda atualização).
Uso manual: python3 tools/anonimizar.py
"""
import glob, json, os, re, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return " ".join(s.lower().split())

ATIVOS = {norm(l) for l in open("tools/ativos.txt", encoding="utf-8") if l.strip()}
ATIVOS.add(norm("Layane Silva Santos Bispo"))

def ativo(nome):
    n = norm(nome)
    if n in ATIVOS:
        return True
    # nome da planilha às vezes vem mais curto/longo que o da base
    return any(n in a or a in n for a in ATIVOS if len(n) > 12)

ARQ_MAPA = "tools/ex_corretores.json"
MAPA = json.load(open(ARQ_MAPA, encoding="utf-8")) if os.path.exists(ARQ_MAPA) else {}

# apelidos usados nas promessas do corujão (lista do grupo) -> nome completo do inativo
APELIDOS = {
    "Larissa": "Larissa Gabriele Vitor", "Ellen": "Ellen Cassia Pereira Cassemiro de Campos",
    "Wanderson": "Wanderson de Carvalho Coutinho", "Márcia": "Márcia Regina Masini Visibelli",
    "Taíssa": "Taíssa Ayane Oliveira da Silva", "Mayara": "Mayara Soares Diogo",
    "Marlene": "Marlene Santana Corrêa dos Santos", "Elton": "Elton Fagundes Merzete",
    "Flávio": "Flávio Henrique Peres Whiteman", "Flávio Whiteman": "Flávio Henrique Peres Whiteman",
    "Ana Paula": "Ana Paula de Souza Leite Aguiar", "Benedito": "Benedito Thomaz Siqueira",
    "Daniel": "Daniel Alves Silva", "João Eduardo": "João Eduardo de Moraes",
    "Lucas": "Lucas Vinícius Ferreira Chaves", "Fran": "Fran (corujão)",
    "Franciely": "Franciely (corujão)", "Kelly": "Kelly (corujão)", "Letícia": "Letícia (corujão)",
    "Valda": "Valda Terezinha Delanhese Francisco",
}

ARQUIVOS = sorted(
    f for f in glob.glob("*/*.html") + glob.glob("*/*.js") + glob.glob("*.html")
    if f not in ("gestao/index.html", "calendario/index.html", "index.html")
)

# quem voltou para a BaseAtivos (reativado ou nome novo que já tinha virado "Ex-corretor N")
# volta a ter o nome no site e sai do mapa (18/12: Maria Cecilia Pina Goda).
_volta = {n: r for n, r in MAPA.items() if norm(n) in ATIVOS}
if _volta:
    for f in ARQUIVOS:
        t = open(f, encoding="utf-8").read(); t0 = t
        for n, r in _volta.items():
            t = re.sub(re.escape(r) + r"(?!\d)", n, t)
        if t != t0:
            open(f, "w", encoding="utf-8").write(t)
    for n in _volta:
        del MAPA[n]
    json.dump(MAPA, open(ARQ_MAPA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("reativados:", ", ".join(_volta))

def rotulo(nome):
    if nome not in MAPA:
        MAPA[nome] = f"Ex-corretor {len(set(MAPA.values())) + 1}"
    return MAPA[nome]

# 1) descobrir inativos novos nos campos de corretor
cands = set()
try:
    s = open("pastas/dados.js", encoding="utf-8").read()
    d = json.loads(s[s.index("{"):s.rindex("}") + 1])
    for p in d.get("pastas", []):
        if len(p) > 5 and p[5]:
            cands.add(p[5])
except Exception as e:
    print("pastas: não li", e)
for f in ARQUIVOS:
    t = open(f, encoding="utf-8").read()
    cands.update(re.findall(r'"nome": "([^"]+)", "gv"', t))           # vendas
    cands.update(re.findall(r'"([^"{}:,]+)":\d+', t))                    # chaves de dias {nome:qtd}
    cands.update(re.findall(r'"([^"{}:,]+)": \d+', t))
    for lst in re.findall(r'(?:squad|fora): \[([^\]]*)\]', t):           # roleta
        cands.update(re.findall(r'"([^"]+)"', lst))
for c in cands:
    if c.startswith("Ex-corretor") or c.endswith("(corujão)"):
        continue
    # só nomes de pessoa (2+ palavras com maiúscula, sem dígitos)
    if re.fullmatch(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ÿ'.]+(?: [\wÀ-ÿ'.]+){1,8}", c) and not re.search(r"\d", c):
        if not c[0].isupper() or c.isupper() and len(c) < 6:
            continue
        if not ativo(c) and not any(w in c for w in ("Equipe", "Mangará", "Display", "Residencial", "LTDA", "Parque", "Condomínio", "Prado", "Ranking", "Time ", "Problemas", "Desistente", "Competição", "Corujinha", "Calendário", "Black", "CORPSA", "DIRECIONAL", "MRPR", "Alta Vista", "Cores da Mata")):
            rotulo(c)
for full in APELIDOS.values():
    rotulo(full)

# 2) trocar
tot = 0
for f in ARQUIVOS:
    t0 = t = open(f, encoding="utf-8").read()
    for nome, lab in MAPA.items():
        t = t.replace(f'"{nome}"', f'"{lab}"')
    if f.startswith("corujao/"):
        for ap, full in APELIDOS.items():
            lab = MAPA[full]
            t = re.sub(rf'((?:\bnome|"nome"):\s*)"{re.escape(ap)}"(,\s*"?prometido)', rf'\1"{lab}"\2', t)
    if t != t0:
        open(f, "w", encoding="utf-8").write(t)
        tot += 1
json.dump(MAPA, open(ARQ_MAPA, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print(f"anonimizar: {len(MAPA)} ex-corretores, {tot} arquivos alterados")
