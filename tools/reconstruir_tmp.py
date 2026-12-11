# Recria os arquivos de trabalho em /tmp a partir das páginas publicadas, para quando o ambiente for trocado
# e o /tmp sumir (aconteceu em 11/12/2026 18:05).
# uso (na raiz do repo): python3 tools/reconstruir_tmp.py
# Gera:
#   /tmp/a/semanas.txt  (blocos ## OPS|AG|VIS|PAS AAAA-MM-DD, das semanas que estão em corretores/index.html; só ativos)
#   /tmp/a/calc.txt     (linhas "DD/MM ops ag vis pas vn " da tendência de gestao/index.html)
# /tmp/a/mes.txt vem da leitura de 'Dezembro/26'!C26:AY35 (ver tools/mes_de_dez.py).
# /tmp/a/ag_final.txt e /tmp/a/real_final.txt vêm da planilha (ver REGRAS.md, "Reconstrução do /tmp").
import re, json, os
os.makedirs('/tmp/a', exist_ok=True)
s = open('corretores/index.html', encoding='utf-8').read()
sem = json.loads(re.search(r'  semanas: (\[.*\]),\n', s).group(1))
d = json.loads(re.search(r'  dados: (\{.*\}),\n', s).group(1))
out = []
for et in ('OPS', 'AG', 'VIS', 'PAS'):
    for i, w in enumerate(sem):
        out.append(f'## {et} {w}')
        for nome, v in d.items():
            q = v[et.lower()][i]
            if q: out.append(f'{nome} {q}')
open('/tmp/a/semanas.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
g = open('gestao/index.html', encoding='utf-8').read()
D = json.loads(re.search(r'const DADOS = (\{.*?\});\n', g).group(1))
calc = [f"{t['semana'][8:]}/{t['semana'][5:7]} {t['ops']} {t['ag']} {t['vis']} {t['pas']} {t['vn']} " for t in D['tendencia']]
open('/tmp/a/calc.txt', 'w', encoding='utf-8').write('\n'.join(calc) + '\n')
print('semanas', len(sem), 'corretores', len(d), '| calc', len(calc))
