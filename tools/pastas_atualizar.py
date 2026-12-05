# Pastas (AC): gera pastas/dados.js a partir da aba "Pastas" (pedido de 05/12/2026 17:10).
# uso (na raiz do repo): python3 tools/pastas_atualizar.py "DD/MM/AAAA HH:MM" < pastas.txt
# pastas.txt = uma linha por pasta: "d/m/aaaa|AC-xxxxxxxx|Status Análise Banco"
#   = colunas A (Data de criação), B (Nome da Avaliação de crédito) e Q (Status Análise Banco).
# NUNCA ler/publicar a coluna D (nome do cliente) nem outras colunas com dados pessoais.
import re, sys, json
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
    elif 'rascunho' in st or not st: s = 'X'   # sem status na planilha conta como rascunho
    else: s = 'E'                              # enviado / em análise
    lin.append([f'{y}-{int(mo):02d}-{int(d):02d}', p[1].strip(), s])
lin.sort(key=lambda x: (x[0], x[1]), reverse=True)
out = {'atualizado': sys.argv[1], 'pastas': lin}
open('pastas/dados.js', 'w').write('// gerado por tools/pastas_atualizar.py — não editar à mão (só data, número da AC e status)\n'
                                   'const PASTAS = ' + json.dumps(out, ensure_ascii=False) + ';\n')
from collections import Counter
print('pastas', len(lin), dict(Counter(x[2] for x in lin)))
