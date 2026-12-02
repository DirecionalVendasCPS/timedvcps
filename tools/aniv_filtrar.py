# Tira do calendário de aniversários quem não está mais ativo (pedido de 02/12/2026).
# uso: python3 tools/aniv_filtrar.py ativos.txt   (ativos.txt = coluna A da BaseAtivos, um nome por linha)
# Fica: quem está na BaseAtivos (corretores e GVs) + quem está em tools/aniversarios_extra.json (GRs, Comercial etc.).
import re, sys, json
sys.path.insert(0, 'tools'); from comum import norm
ativos = [norm(l) for l in open(sys.argv[1]) if l.strip()]
if len(ativos) < 20: sys.exit('lista de ativos curta demais (%d) — nada foi alterado' % len(ativos))
extra = {norm(x['nome']) for x in json.load(open('tools/aniversarios_extra.json'))}
def ativo(n):
    n = norm(n)
    return n in extra or any(a == n or a.startswith(n + ' ') or n.startswith(a + ' ') for a in ativos)
P = 'calendario/index.html'; c = open(P).read()
bl = re.search(r'const ANIVERSARIOS = \[(.*?)\n\];', c, re.S)
lst = [json.loads(l.strip().rstrip(',')) for l in bl.group(1).strip().splitlines()]
fica = [x for x in lst if ativo(x['nome'])]
for x in lst:
    if x not in fica: print('removido:', x['nome'], x['dia'][3:] + '/' + x['dia'][:2])
c = c.replace(bl.group(0), 'const ANIVERSARIOS = [\n' + ',\n'.join('  ' + json.dumps(x, ensure_ascii=False) for x in fica) + '\n];')
open(P, 'w').write(c)
