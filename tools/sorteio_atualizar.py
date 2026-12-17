#!/usr/bin/env python3
"""Gera corujao/sorteio.js (sorteio do último corujão do ano, 17/12/2026) a partir do DADOS de corujao/index.html.
Roda dentro de tools/run_cj.sh depois do corujao_atualizar.py. A página corujao/sorteio.html junta com corujao/analise.js
(conversão das visitas de sábado). Uso: python3 tools/sorteio_atualizar.py"""
import json, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open('corujao/index.html', encoding='utf-8').read()
a = s.index('const DADOS = {'); b = s.index('\n};', a); bl = s[a:b]
dia = re.search(r'  dia: "([^"]+)"', bl).group(1)
if dia != '2026-12-17':
    print('sorteio: corujão atual não é o de 17/12, sorteio.js mantido'); raise SystemExit
refresh = re.search(r'  refresh: "([^"]+)"', bl).group(1)
eq = {l: (n, gv, gr) for n, gv, gr, l in re.findall(r'\{nome: "([^"]+)", gv: "([^"]+)", gr: "([^"]+)", lista: "([^"]+)"\}', bl)}
linhas = []
for n, p, f in re.findall(r'\{nome: "([^"]+)", prometido: (\d+), feito: (\d+)\}', bl):
    nome, gv, gr = eq.get(n, (n, '', ''))
    linhas.append({'lista': n, 'nome': nome, 'gv': gv, 'gr': gr, 'prometido': int(p), 'feito': int(f)})
d = {'dia': dia, 'sabado': '2026-12-19', 'apuracao': '2026-12-21', 'refresh': refresh, 'linhas': linhas}
open('corujao/sorteio.js', 'w', encoding='utf-8').write('// gerado por tools/sorteio_atualizar.py — não editar à mão\nconst SORTEIO = ' + json.dumps(d, ensure_ascii=False, indent=1) + ';\n')
print(f'sorteio: {len(linhas)} corretores na lista')
