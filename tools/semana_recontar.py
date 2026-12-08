# Reconta os blocos OPS (pela aba OPs2°Sem) e PAS (pelo pastas.txt) da semana atual e da anterior em /tmp/a/semanas.txt.
# Uso: python3 tools/semana_recontar.py ARQ_OPS_JSON AAAA-MM-DD(início semana atual) [ARQ_PASTAS_TXT]
# ARQ_OPS_JSON = resultado salvo de get_spreadsheet com ranges ["OPs2°Sem!A2:A900","OPs2°Sem!Q2:Q900"].
import json, re, sys
from collections import Counter
from datetime import date, timedelta
t = open(sys.argv[1]).read(); d = json.loads(t[t.index('{'):]); d = d.get('content', d)
cols = [[(r.get('values') or [{}])[0].get('formattedValue', '') for r in b.get('rowData', [])] for b in d['sheets'][0]['data']]
n = max(map(len, cols)); cols = [c + [''] * (n - len(c)) for c in cols]
ini = date.fromisoformat(sys.argv[2]); ant = ini - timedelta(days=7)
def dt(s):
    m = re.match(r'(\d+)/(\d+)/(\d+)', s or ''); return date(int(m[3]), int(m[2]), int(m[1])) if m else None
atual, prev = [], []
for a, q in zip(*cols):
    x = dt(a)
    if not x: continue
    if x >= ini: atual.append(q)
    elif x >= ant: prev.append(q)
S = open('/tmp/a/semanas.txt').read()
def put(s, hdr, c):
    L = s.split('\n')
    if hdr not in L: L += [hdr]
    i = L.index(hdr); j = i + 1
    while j < len(L) and not L[j].startswith('## '): j += 1
    L[i + 1:j] = [f'{k} {v}' for k, v in sorted(c.items(), key=lambda x: -x[1])]; return '\n'.join(L)
S = put(S, f'## OPS {ini}', Counter(atual)); S = put(S, f'## OPS {ant}', Counter(prev))
open('/tmp/q5.txt', 'w').write('\n'.join(atual) + '\n'); open('/tmp/q4.txt', 'w').write('\n'.join(prev) + '\n')
msg = f'OPS {ini}: {len(atual)} | OPS {ant}: {len(prev)}'
if len(sys.argv) > 3:
    pas = Counter(l.split('|')[5] for l in open(sys.argv[3]).read().splitlines() if dt(l.split('|')[0]) and dt(l.split('|')[0]) >= ini)
    S = put(S, f'## PAS {ini}', pas); msg += f' | PAS {ini}: {sum(pas.values())}'
open('/tmp/a/semanas.txt', 'w').write(S)
print(msg)
