# Pastas (AC): gera pastas/dados.js a partir da aba "Pastas" (pedido de 05/12/2026 17:10).
# uso (na raiz do repo): python3 tools/pastas_atualizar.py "DD/MM/AAAA HH:MM" < pastas.txt
# pastas.txt = uma linha por pasta: "d/m/aaaa|AC-xxxxxxxx|Status|FID|Imobiliária|Corretor|Empreendimento|Correspondente"
#   = colunas A, B, Q, C, E, F, G, H da aba Pastas, + "|Valor compra e venda|Renda Apurada|Valor do Financiamento" (J, K, L).
# Pedido de 05/12 17:26-17:27: todas as colunas C–L menos a D (nome do cliente) e a I (justificativa).
# NUNCA ler/publicar a coluna D (nome do cliente) nem a I (justificativa).
import re, sys, json, os
from collections import Counter
def num(v):
    v = (v or '').strip().replace('R$', '').replace(' ', '')
    if not v: return None
    if ',' in v: v = v.replace('.', '').replace(',', '.')
    try: return round(float(v), 2)
    except ValueError: return None
def fmt_imob(t):
    t = re.sub(r'^DIRECIONAL VENDAS SPI\s*[–-]\s*EQUIPE\s+', 'Equipe ', (t or '').strip(), flags=re.I)
    t = ' '.join(w.capitalize() if w.isupper() else w for w in t.split())
    return re.sub(r'^Equipe Shirley( Pina)?$', 'Equipe Pina', t)  # 14/12: GV Shirley = Pina
def fmt_cor(t):
    t = re.sub(r'^(.*?)((?: \S+)+)\2$', r'\1\2', ' '.join((t or '').split()))  # "Layane ... Bispo Silva Santos Bispo" duplicado
    return ' '.join(w.capitalize() if w.isupper() and len(w) > 2 else (w.lower() if w.isupper() else w) for w in t.split())
import json as _js, unicodedata as _ud
def norm_(x): return ' '.join(_ud.normalize('NFD', x).encode('ascii', 'ignore').decode().lower().split())
GVJ = {norm_(k): v for k, v in _js.load(open('tools/gv.json')).items()}
EQ_NOME = {'Aldinei': 'Equipe Aldinei Rezende', 'Ícaro': 'Equipe Icaro Miranda', 'Débora': 'Equipe Debora Feriani', 'Mada': 'Equipe Madeleine Borges', 'Bruno': 'Equipe Bruno Miccoli'}
lin = []
fgts = {}
for l in sys.stdin.read().splitlines():
    p = l.strip().split('|')
    if len(p) < 2 or not p[1].strip(): continue
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', p[0])
    if not m: continue
    d, mo, y = m.groups()
    st = (p[2] if len(p) > 2 else '').strip().lower()
    if 'aprovad' in st and 'reprov' not in st: s = 'A'
    elif 'reprov' in st: s = 'R'
    elif 'rascunho' in st: s = 'X'
    elif not st:
        # sem status: pasta recente (até 30 dias) = aguardando o banco (enviado p/ análise); antiga = rascunho
        import datetime
        ref = datetime.date(*map(int, reversed(re.match(r'(\d+)/(\d+)/(\d+)', sys.argv[1]).groups())))
        s = 'E' if (ref - datetime.date(int(y), int(mo), int(d))).days <= 30 else 'X'
    else: s = 'E'                              # enviado / em análise
    x = (p + [''] * 11)[3:11]
    imob = re.sub(r'^DIRECIONAL VENDAS SPI\s*[–-]\s*EQUIPE\s+', 'Equipe ', x[1].strip(), flags=re.I)
    imob = ' '.join(w.capitalize() if w.isupper() else w for w in imob.split())
    imob = re.sub(r'^Equipe Shirley( Pina)?$', 'Equipe Pina', imob)  # 14/12: GV Shirley = Pina
    cor = fmt_cor(x[2])
    if imob == 'Equipe Pina':  # 22/12: excluir qualquer vínculo de Shirley Pina -> equipe atual do corretor (BaseAtivos/gv.json)
        _gv = GVJ.get(norm_(cor)); imob = EQ_NOME.get(_gv, 'Sem equipe ativa')
    if len(p) > 11: fgts[p[1].strip()] = num(p[11])
    lin.append([f'{y}-{int(mo):02d}-{int(d):02d}', p[1].strip(), s, x[0].strip(), imob, cor, x[3].strip(), x[4].strip(), num(x[5]), num(x[6]), num(x[7])])
# venda (pedido de 07/12/2026): FID da pasta encontrado na aba Vendas (coluna Q FID) -> mês da venda (AK) no 12º campo.
# /tmp/pas/vendas_fid.txt = linhas "FID|AAAA-MM" (FID sem ponto). Sem o arquivo, mantém o que já estava publicado (por AC).
import os
vfid = {}
vtipo = {}
if os.path.exists('/tmp/pas/vendas_fid.txt'):
    for l in open('/tmp/pas/vendas_fid.txt').read().splitlines():
        a = l.split('|')
        if len(a) >= 2 and a[0].strip():
            vfid[a[0].strip()] = a[1].strip()
            if len(a) > 2: vtipo[a[0].strip()] = a[2].strip()  # C = comercial, F = marcada como facilitada (com AC/FID)
else:
    try:
        old = json.loads(re.search(r'const PASTAS = (.*);', open('pastas/dados.js').read()).group(1))
        ant = {x[1]: x[11] for x in old['pastas'] if len(x) > 11 and x[11]}
        antt = {x[1]: x[13] for x in old['pastas'] if len(x) > 13 and x[13]}
        for x in lin:
            if x[1] in ant: vfid[x[3].replace('.', '')] = ant[x[1]]
            if x[1] in antt: vtipo[x[3].replace('.', '')] = antt[x[1]]
    except Exception: pass
for x in lin: x.append(vfid.get(x[3].replace('.', ''), ''))
# FGTS apurado (Pastas N, pedido de 07/12/2026) no 13º campo; sem a coluna lida, mantém o publicado (por AC)
if not fgts:
    try:
        old = json.loads(re.search(r'const PASTAS = (.*);', open('pastas/dados.js').read()).group(1))
        fgts = {x[1]: x[12] for x in old['pastas'] if len(x) > 12}
    except Exception: pass
for x in lin: x.append(fgts.get(x[1]))
# 14º campo: tipo da venda (C/F) quando a pasta virou venda
for x in lin: x.append(vtipo.get(x[3].replace('.', ''), 'C') if x[11] else '')
lin.sort(key=lambda x: (x[0], x[1]), reverse=True)
# vendas facilitadas (pedidos de 07/12/2026): aba Vendas com G "Venda facilitada" = verdadeiro e SEM FID (Q); mês = Data Confirmação
# Venda 2.0 (F), ou o mês da venda (AK) se F estiver vazia. Não passam por pasta. /tmp/pas/fac_lista.json = [[AAAA-MM, Imobiliária (S),
# Corretor (T), Empreendimento (D)], ...] — nunca a coluna M/Z (cliente). Sem o arquivo, mantém o que já estava publicado.
fac_l = []
if os.path.exists('/tmp/pas/fac_lista.json'):
    for x_ in json.load(open('/tmp/pas/fac_lista.json')): fac_l.append([x_[0], fmt_imob(x_[1]), fmt_cor(x_[2]), x_[3]] + ([x_[4]] if len(x_) > 4 else []))  # 5º = data (Confirmação 2.0, ou data da venda)
else:
    try: fac_l = json.loads(re.search(r'const PASTAS = (.*);', open('pastas/dados.js').read()).group(1)).get('fac', [])
    except Exception: pass
fac = dict(Counter(x[0] for x in fac_l))
out = {'atualizado': sys.argv[1], 'pastas': lin, 'facilitadas': fac, 'fac': fac_l}
open('pastas/dados.js', 'w').write('// gerado por tools/pastas_atualizar.py — não editar à mão (só dados internos: AC, FID, equipe, corretor, empreendimento, correspondente; nada do cliente)\n'
                                   'const PASTAS = ' + json.dumps(out, ensure_ascii=False) + ';\n')
from collections import Counter
print('pastas', len(lin), dict(Counter(x[2] for x in lin)), '| com venda:', sum(1 for x in lin if x[11]))
