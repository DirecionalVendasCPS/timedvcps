# Converte o resultado salvo de get_spreadsheet (ranges, nesta ordem: "Pastas!A1:C1000", "Pastas!E1:H1000",
# "Pastas!Q1:Q1000", "Pastas!J1:L1000", "Pastas!N1:N1000" (FGTS apurado, desde 07/12); fields sheets.data.rowData.values.formattedValue) em pastas.txt para
# tools/pastas_atualizar.py. Uso: python3 tools/pastas_ler.py ARQUIVO_JSON > /tmp/pas/pastas.txt
# A coluna D (nome do cliente) e a I (justificativa) NUNCA entram.
import json, sys
j = json.load(open(sys.argv[1]))
j = j.get('content', j)
dat = j['sheets'][0]['data']
col = lambda d: [[(v.get('formattedValue', '') if v else '') for v in r.get('values', [])] for r in d.get('rowData', [])]
ac, eh, q, jl = (col(d) for d in dat[:4])
n = col(dat[4]) if len(dat) > 4 else []
pega = lambda t, i, n: ((t[i] if i < len(t) else []) + [''] * n)[:n]
for i in range(1, len(ac)):
    a = pega(ac, i, 3)
    if not a[1]: continue
    linha = [a[0], a[1], pega(q, i, 1)[0], a[2]] + pega(eh, i, 4) + pega(jl, i, 3) + pega(n, i, 1)
    print('|'.join(x.replace('|', '/').strip() for x in linha))
