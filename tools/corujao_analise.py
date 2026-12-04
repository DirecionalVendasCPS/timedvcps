# Análises do Corujão (pedido de 03/12/2026): cada agendamento criado no dia do corujão virou visita?
# uso (na raiz do repo): python3 tools/corujao_analise.py "DD/MM/AAAA HH:MM" < linhas.txt
# linhas.txt = uma linha por agendamento criado no dia do corujão (aba Agendamentos, colunas E, H, J):
#   "d/m/aaaa|T ou F|NOME"  (data agendada | Visita Realizada | corretor)
# Nunca ler a coluna C (nome do cliente). Grava corujao/analise.js (só corretor, GV, GR, data e se virou visita).
import re, sys, json
sys.path.insert(0, 'tools'); from comum import *
s = open('corujao/index.html').read()
a = s.index('const DADOS = {'); b = s.index('\n};', a); bloco = s[a:b]
dia = re.search(r'  dia: "([^"]+)"', bloco).group(1)
ate = (re.search(r'  ate: "([^"]+)"', bloco) or re.search(r'  dia: "([^"]+)"', bloco)).group(1)
eq = re.findall(r'\{nome: "([^"]+)", gv: "([^"]+)", gr: "([^"]+)", lista:', bloco)
por_nome = {norm(n): (n, gv, gr) for n, gv, gr in eq}
base = base_corretores()
ag = []
for l in sys.stdin.read().splitlines():
    p = l.strip().split('|')
    if len(p) != 3: continue
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', p[0])
    if not m: continue
    d, mo, y = m.groups()
    data = f'{y}-{int(mo):02d}-{int(d):02d}'
    nb = nome_bonito(p[2], base)
    n, gv, gr = por_nome.get(norm(nb), (nb, base.get(norm(nb), (nb, '—', '—'))[1], base.get(norm(nb), (nb, '—', '—'))[2]))
    ag.append({'nome': n, 'gv': gv, 'gr': gr, 'data': data, 'vis': p[1].strip().upper().startswith('T')})
ag.sort(key=lambda x: (x['data'], x['nome']))
out = {'dia': dia, 'ate': ate, 'refresh': sys.argv[1], 'base': [{'nome': n, 'gv': gv, 'gr': gr} for n, gv, gr in eq], 'ag': ag}
open('corujao/analise.js', 'w').write('// gerado por tools/corujao_analise.py — não editar à mão\nconst ANALISE = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')
val = [x for x in ag if x['data'] <= ate]
print('análise corujão', dia, '| agendamentos', len(ag), '| válidos', len(val), '| visitas', sum(x['vis'] for x in val),
      '| sem GV:', sorted({x['nome'] for x in ag if x['gv'] == '—'}))
