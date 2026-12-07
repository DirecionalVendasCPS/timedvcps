# Pastas (AC): gera pastas/dados.js a partir da aba "Pastas" (pedido de 05/12/2026 17:10).
# uso (na raiz do repo): python3 tools/pastas_atualizar.py "DD/MM/AAAA HH:MM" < pastas.txt
# pastas.txt = uma linha por pasta: "d/m/aaaa|AC-xxxxxxxx|Status|FID|Imobiliária|Corretor|Empreendimento|Correspondente"
#   = colunas A, B, Q, C, E, F, G, H da aba Pastas, + "|Valor compra e venda|Renda Apurada|Valor do Financiamento" (J, K, L).
# Pedido de 05/12 17:26-17:27: todas as colunas C–L menos a D (nome do cliente) e a I (justificativa).
# NUNCA ler/publicar a coluna D (nome do cliente) nem a I (justificativa).
import re, sys, json
def num(v):
    v = (v or '').strip().replace('R$', '').replace(' ', '')
    if not v: return None
    if ',' in v: v = v.replace('.', '').replace(',', '.')
    try: return round(float(v), 2)
    except ValueError: return None
lin = []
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
    cor = ' '.join(w.capitalize() if w.isupper() and len(w) > 2 else (w.lower() if w.isupper() else w) for w in x[2].split())
    lin.append([f'{y}-{int(mo):02d}-{int(d):02d}', p[1].strip(), s, x[0].strip(), imob, cor, x[3].strip(), x[4].strip(), num(x[5]), num(x[6]), num(x[7])])
# venda (pedido de 07/12/2026): FID da pasta encontrado na aba Vendas (coluna Q FID) -> mês da venda (AK) no 12º campo.
# /tmp/pas/vendas_fid.txt = linhas "FID|AAAA-MM" (FID sem ponto). Sem o arquivo, mantém o que já estava publicado (por AC).
import os
vfid = {}
if os.path.exists('/tmp/pas/vendas_fid.txt'):
    for l in open('/tmp/pas/vendas_fid.txt').read().splitlines():
        a = l.split('|')
        if len(a) == 2 and a[0].strip(): vfid[a[0].strip()] = a[1].strip()
else:
    try:
        old = json.loads(re.search(r'const PASTAS = (.*);', open('pastas/dados.js').read()).group(1))
        ant = {x[1]: x[11] for x in old['pastas'] if len(x) > 11 and x[11]}
        for x in lin:
            if x[1] in ant: vfid[x[3].replace('.', '')] = ant[x[1]]
    except Exception: pass
for x in lin: x.append(vfid.get(x[3].replace('.', ''), ''))
lin.sort(key=lambda x: (x[0], x[1]), reverse=True)
# vendas facilitadas (pedido de 07/12/2026): não passam por pasta; contam pelo mês da venda (AK) quando G "Venda facilitada" = verdadeiro e H "Venda Comercial?" ≠ verdadeiro (as marcadas nas duas são comerciais e já entram pela pasta).
# /tmp/pas/vendas_fac.txt = linhas "AAAA-MM|n". Sem o arquivo, mantém o que já estava publicado.
fac = {}
if os.path.exists('/tmp/pas/vendas_fac.txt'):
    for l in open('/tmp/pas/vendas_fac.txt').read().splitlines():
        a = l.split('|')
        if len(a) == 2 and a[1].strip().isdigit(): fac[a[0].strip()] = int(a[1])
else:
    try: fac = json.loads(re.search(r'const PASTAS = (.*);', open('pastas/dados.js').read()).group(1)).get('facilitadas', {})
    except Exception: pass
out = {'atualizado': sys.argv[1], 'pastas': lin, 'facilitadas': fac}
open('pastas/dados.js', 'w').write('// gerado por tools/pastas_atualizar.py — não editar à mão (só dados internos: AC, FID, equipe, corretor, empreendimento, correspondente; nada do cliente)\n'
                                   'const PASTAS = ' + json.dumps(out, ensure_ascii=False) + ';\n')
from collections import Counter
print('pastas', len(lin), dict(Counter(x[2] for x in lin)), '| com venda:', sum(1 for x in lin if x[11]))
