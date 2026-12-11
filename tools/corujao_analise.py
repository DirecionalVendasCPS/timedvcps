# Análises do Corujão (pedido de 03/12/2026): cada agendamento criado no(s) dia(s) do corujão virou visita?
# uso (na raiz do repo):
#   corujão atual:   python3 tools/corujao_analise.py "DD/MM/AAAA HH:MM" < linhas.txt
#   outro corujão:   python3 tools/corujao_analise.py "DD/MM/AAAA HH:MM" --dias 2026-11-26,2026-11-27 --ate 2026-11-29 --rotulo "Corujão 26+27/11 p/ 28-29/11" < linhas.txt
# linhas.txt = uma linha por agendamento criado no(s) dia(s) do corujão (aba Agendamentos, colunas E, H, J):
#   "d/m/aaaa|T ou F|NOME"  (data agendada | Visita Realizada | corretor)
# Nunca ler a coluna C (nome do cliente). Grava/atualiza a entrada do corujão em corujao/analise.js
# (só corretor, GV, GR, data e se virou visita). Só corujões de fim de semana (pedido de 03/12 23:49).
import re, sys, json, os
sys.path.insert(0, 'tools'); from comum import *
args = sys.argv[1:]
refresh = args[0]
opt = {args[i][2:]: args[i + 1] for i in range(1, len(args) - 1, 2) if args[i].startswith('--')}
s = open('corujao/index.html').read()
a = s.index('const DADOS = {'); b = s.index('\n};', a); bloco = s[a:b]
eq = re.findall(r'\{nome: "([^"]+)", gv: "([^"]+)", gr: "([^"]+)", lista:', bloco)
if 'dias' in opt:
    dias = opt['dias'].split(','); ate = opt['ate']
else:
    dias = [re.search(r'  dia: "([^"]+)"', bloco).group(1)]
    ate = (re.search(r'  ate: "([^"]+)"', bloco) or re.search(r'  dia: "([^"]+)"', bloco)).group(1)
def br(iso): return iso[8:10] + '/' + iso[5:7]
rotulo = opt.get('rotulo') or ('Corujão ' + '+'.join(br(d) for d in dias))
# equipe: lista atual do corujão; quem não está nela vem da base de agendamentos; quem saiu, das páginas antigas do corujão
por_nome = {norm(n): (n, gv, gr) for n, gv, gr in eq}
base = base_corretores()
antigos = {}
for f in sorted(os.listdir('corujao')):
    if re.match(r'\d{4}-\d{2}-\d{2}\.html$', f):
        for n, gv, gr in re.findall(r'\{nome: "([^"]+)", gv: "([^"]+)", gr: "([^"]+)"', open('corujao/' + f).read()):
            antigos[norm(n)] = (n, 'Débora' if gv == 'Ivan' else gv, gr)
ag = []
for l in sys.stdin.read().splitlines():
    p = l.strip().split('|')
    if len(p) != 3: continue
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', p[0])
    if not m: continue
    d, mo, y = m.groups()
    nb = nome_bonito(p[2], base)
    k = norm(nb)
    n, gv, gr = por_nome.get(k) or (base[k] if k in base else None) or antigos.get(k) or (nb, '—', '—')
    if norm(n).startswith('marcia regina'): gv = 'Bruno'
    if gr in ('Takeashi', 'Gustavo') and f'{y}-{int(mo):02d}-{int(d):02d}' >= '2026-12-08': gr = 'Bruna'  # 11/12: desde 08/12 GR Bruna no lugar de Takeashi e Gustavo
    ag.append({'nome': n, 'gv': gv, 'gr': gr, 'data': f'{y}-{int(mo):02d}-{int(d):02d}', 'vis': p[1].strip().upper().startswith('T')})
ag.sort(key=lambda x: (x['data'], x['nome']))
chave = '+'.join(dias)
P = 'corujao/analise.js'
lista = []
if os.path.exists(P):
    t = open(P).read()
    mm = re.search(r'const ANALISES = (\[.*\]);', t, re.S)
    if mm: lista = json.loads(mm.group(1))
lista = [x for x in lista if x['chave'] != chave]
lista.append({'chave': chave, 'rotulo': rotulo, 'dias': dias, 'ate': ate, 'refresh': refresh, 'ag': ag})
lista.sort(key=lambda x: x['dias'][0], reverse=True)
base_atual = [{'nome': n, 'gv': gv, 'gr': gr} for n, gv, gr in eq]
open(P, 'w').write('// gerado por tools/corujao_analise.py — não editar à mão\n'
                   'const BASE = ' + json.dumps(base_atual, ensure_ascii=False) + ';\n'
                   'const ANALISES = ' + json.dumps(lista, ensure_ascii=False, indent=1) + ';\n')
val = [x for x in ag if x['data'] <= ate]
print(rotulo, '| agendamentos', len(ag), '| válidos', len(val), '| visitas', sum(x['vis'] for x in val),
      '| sem GV:', sorted({x['nome'] for x in ag if x['gv'] == '—'}))
