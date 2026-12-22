# Atualiza vendas/index.html com as vendas da aba "contador de vendas".
# uso (na raiz do repo): python3 tools/vendas_atualizar.py < consultas.txt
# consultas.txt = texto (get_page_text) de 4 consultas gviz à aba, cada uma depois de uma linha marcadora:
#   ## SW  -> select A,S,T,U,W where A is not null and (U >= date 'INICIO' or W >= date 'INICIO')
#   ## D   -> select A,D (mesmo where)      ## P -> select A,P (mesmo where)      ## M -> select A,M (mesmo where)
# INICIO = primeiro mês do calendário (DADOS.inicio, hoje 2026-09-01).
# (08/12/2026: com a seção ## ST vale a regra nova — ver no código.)
# Regras do usuário: 1) se o mês da confirmação (W) existir, a venda conta nesse mês; senão no mês da venda (U);
# 2) o placar mostra o mês vigente (o calendário mostra os outros); 3) com FID (S) OU com
# Data Confirmação Venda 2.0 (T) = Comercial; 4) Facilitada só quando FID e T estão ambos em branco.
import re, sys, json
sys.path.insert(0, 'tools'); from comum import *
P = 'vendas/index.html'
txt = sys.stdin.read()
partes, atual = {}, None
for l in txt.splitlines():
    m = re.match(r'\s*##\s*(SW|D|P|M|ST)\b', l)
    if m: atual = m.group(1); partes[atual] = {}; continue
    m = re.match(r'\s*(OP-\d+)\s+(.*?)\s*$', l)
    if m and atual: partes[atual][m.group(1)] = m.group(2)
for k in ('SW', 'D', 'P', 'M'):
    if k not in partes: sys.exit('faltou a consulta ## ' + k)
base = base_corretores()
DONO = {'MADELEINE BORGES': 'Mada', 'BRUNO MICCOLI DE OLIVEIRA': 'Bruno', 'ALDINEI REZENDE FAGUNDES': 'Aldinei', 'ICARO ZIVKO MIRANDA': 'Ícaro',
        'IVAN DE AGUIAR NASCIMENTO': 'Ivan', 'SHIRLEY DO NASCIMENTO PINA': 'Pina', 'SANDRO ANTONIO DA SILVA': 'Sandro', 'LAIS SILVA BASTOS PASLAUSKI': 'Lais',
        'GIANLUCCA VASCONCELOS PUGLIESI': 'Gianlucca', 'ARTHUR SIMAS ANDRIACA': 'Arthur'}
GR = {'Aldinei': 'Takeashi', 'Ícaro': 'Takeashi', 'Icaro': 'Takeashi', 'Pina': 'Takeashi', 'Mada': 'Patricia', 'Bruno': 'Patricia', 'Sandro': 'Patricia', 'Ivan': 'Gustavo', 'Gustavo': 'Gustavo', 'Débora': 'Gustavo'}
s0 = open(P).read()
inicio = re.search(r'  inicio: "(\d{4}-\d{2})"', s0).group(1)
def mes(txt):
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', txt or '')
    if not m or int(m.group(3)) > 2100: return None
    return f'{m.group(3)}-{int(m.group(2)):02d}'
D8 = r'\d{1,2}/\d{1,2}/\d{4}'
vendas, ruins, migradas = [], [], []
import os
VN_DATAS = json.load(open('tools/vn_datas.json')) if os.path.exists('tools/vn_datas.json') else {}
VN_DIA = []
GVJ = {norm(k): v for k, v in json.load(open('tools/gv.json')).items()}
for op, resto in partes['SW'].items():
    m = re.fullmatch(rf'(?:([\d.]+)\s+)?(?:({D8})\s+)?({D8})\s+({D8})', resto)
    if not m: ruins.append(op); continue
    fid, t, u, w = m.groups()
    ym = mes(w) or mes(u)
    # Facilitada Migrada (pedido do usuário 25/11): sem FID, com Data Confirmação Venda 2.0 (T) de um mês
    # anterior ao mês da venda (U). Entra no mês da venda, só no total da meta (não nas equipes nem no ranking).
    mu, mt = mes(u), mes(t)
    if not fid and mt and mu and mt < mu and mu >= inicio:
        dono = partes['D'].get(op, '')
        gv = DONO.get(norm(dono), dono.split()[0].title() if dono else '?')
        if gv.startswith('Shirley'): gv = 'Pina'
        if gv == 'Pina' and mu >= '2026-12': gv = GVJ.get(norm(nome_bonito(partes['P'].get(op, '?'), base)), 'Pina')
        mg = {'mes': mu, 'nome': nome_bonito(partes['P'].get(op, '?'), base), 'gv': gv, 'projeto': partes['M'].get(op, '?'), 'tipo': 'Facilitada Migrada'}
        if gv in GR: mg['gr'] = 'Bruna' if mu >= '2026-12' and GR[gv] in ('Takeashi', 'Gustavo') else GR[gv]
        # 14/12: se virou comercial (Ativado + Fechado e ganho), conta como Comercial e sai das migradas
        _st = (partes.get('ST', {}).get(op, '') + ';;;').split(';')
        if not (_st[0] == 'Ativado' and _st[1].lower().startswith('fechado e ganh') and mes(_st[2])):
            migradas.append(mg)
    # REGRA NOVA (usuário 08/12/2026 12:31/12:46), quando há a seção ## ST ("OP Status;Fase;Data de ativação;G"):
    # Comercial = Status "Ativado" + Fase "Fechado e ganho" + Data de ativação -> conta no mês da ATIVAÇÃO.
    # Facilitada = coluna G "Venda facilitada" verdadeira e não comercial -> mês da confirmação (W) ou da venda (U).
    # O resto (distratadas, rascunho/proposta não facilitada) não conta.
    if 'ST' in partes:
        stt = (partes['ST'].get(op, '') + ';;;;').split(';')
        if stt[0] == 'Ativado' and stt[1].lower().startswith('fechado e ganh') and mes(stt[2]):
            tipo, ym = 'Comercial', mes(stt[2])
        elif stt[4] == 'H' and fid and stt[0] != 'Distratado':
            # 19/12 (usuário): coluna H "Venda Comercial?" verdadeira + FID = COMERCIAL (mês da Confirmação 2.0 / venda)
            tipo, ym = 'Comercial', mes(t) or mes(u)
        elif stt[3] == 'G' and stt[0] != 'Distratado':  # facilitada = G e não comercial (mesmo já com FID, 21/12)
            tipo = 'Facilitada'
        else:
            continue
        if not ym or ym < inicio: continue
    else:
        if not ym or ym < inicio: continue
        tipo = 'Comercial' if fid or t else 'Facilitada'
    dono = partes['D'].get(op, '')
    gv = DONO.get(norm(dono), dono.split()[0].title() if dono else '?')
    if gv.startswith('Shirley'): gv = 'Pina'  # 14/12: GV Shirley = Pina (mesma pessoa)
    if gv == 'Ivan' and ym >= '2026-12': gv = 'Débora'  # 02/12: equipe do Ivan foi para a Débora (segue a planilha)
    if gv == 'Pina' and ym >= '2026-12':  # 22/12: usuário pediu excluir qualquer vínculo de Shirley Pina -> GV atual do corretor (BaseAtivos/gv.json)
        _n = nome_bonito(partes['P'].get(op, '?'), base); gv = GVJ.get(norm(_n), 'Pina')
    v = {'mes': ym, 'nome': nome_bonito(partes['P'].get(op, '?'), base), 'gv': gv, 'projeto': partes['M'].get(op, '?'), 'tipo': tipo}
    # 21/12: dia da venda p/ o VN semanal da Gestão: ativação (Ativado) > Confirmação 2.0 (T) > 1ª vez vista (tools/vn_datas.json)
    _d = None
    if 'ST' in partes:
        _d = stt[2] if (stt[0] == 'Ativado' and mes(stt[2])) else None
    if not _d and t and mes(t) == ym: _d = t
    if not _d and ym == agora().strftime('%Y-%m'):
        _d = VN_DATAS.setdefault(op, agora().strftime('%d/%m/%Y'))
    if _d: VN_DIA.append({'op': op, 'gv': gv, 'mes': ym, 'dia': _d, 'tipo': tipo})
    if gv in GR: v['gr'] = 'Bruna' if ym >= '2026-12' and GR[gv] in ('Takeashi', 'Gustavo') else GR[gv]
    vendas.append(v)
if ruins: print('linhas que não consegui ler:', ruins)
json.dump(VN_DATAS, open('tools/vn_datas.json', 'w'), ensure_ascii=False, indent=0, sort_keys=True)
json.dump(VN_DIA, open('tools/vn_semanas.json', 'w'), ensure_ascii=False, indent=0)
vendas.sort(key=lambda v: (v['mes'], v['gv'], v['nome']))
# 14/12/2026 (pedido do usuário 12:02): meses já fechados (antes do mês vigente) ficam como estavam publicados
# (vendas e Facilitadas Migradas), para não perder o histórico; o mês vigente vem inteiro da planilha, inclusive as
# migradas que a planilha passou para ele (elas aparecem no mês antigo E no mês atual).
_vig = agora().strftime('%Y-%m')
def _lista(nome):
    i0 = s0.index(f'  {nome}: [\n'); f0 = s0.index('\n  ]', i0)
    return [json.loads(l.strip().rstrip(',')) for l in s0[i0:f0].splitlines()[1:] if l.strip().startswith('{')]
vendas = [v for v in _lista('vendas') if v['mes'] < _vig] + [v for v in vendas if v['mes'] >= _vig]
migradas = [v for v in _lista('migradas') if v['mes'] < _vig] + [v for v in migradas if v['mes'] >= _vig]
migradas.sort(key=lambda v: (v['mes'], v['gv'], v['nome']))
s = s0
mi = s.index('  migradas: [\n'); mf = s.index('\n  ],\n', mi)
s = s[:mi] + '  migradas: [\n' + ',\n'.join('    ' + json.dumps(v, ensure_ascii=False) for v in migradas) + s[mf:]
ini = s.index('  vendas: [\n'); fim = s.index('\n  ]\n};', ini)
antes = s[ini:fim]
novo = '  vendas: [\n' + ',\n'.join('    ' + json.dumps(v, ensure_ascii=False) for v in vendas)
vig = agora().strftime('%Y-%m')
mudou = antes != novo
s = s[:ini] + novo + s[fim:]
s = re.sub(r'  mes: "[^"]+",', f'  mes: "{vig}",', s, count=1)
s = re.sub(r'  atualizado: "[^"]+",', f'  atualizado: "{agora().strftime("%Y-%m-%dT%H:%M:00-03:00")}",', s, count=1)
s = grava_refresh(s)
open(P, 'w').write(s)
from collections import Counter
c = Counter((v['mes'], v['tipo']) for v in vendas)
print('vendas mudaram' if mudou else 'vendas sem mudança')
for k in sorted({v['mes'] for v in vendas}):
    if k >= '2026-09': print(k, c[(k, 'Comercial')] + c[(k, 'Facilitada')], 'com', c[(k, 'Comercial')], 'fac', c[(k, 'Facilitada')], 'migradas', sum(1 for v in migradas if v['mes'] == k))
