# Monta os arquivos de vendas a partir de UMA leitura da aba Vendas (get_spreadsheet salvo em arquivo) com
# ranges ["Vendas!B1:H120","Vendas!N1:Q120","Vendas!S1:T120","Vendas!AK1:AK120"]  (NUNCA M nem Z = nomes de clientes).
# Gera /tmp/a/vendas_full.json, /tmp/a/vendas_status.json, /tmp/a/vendas.txt (SW/D/P/M/ST), /tmp/pas/vendas_fid.txt,
# /tmp/pas/fac_lista.json e /tmp/pas/vendas_fac.txt. Regras do usuário (08/12/2026): comercial = Status "Ativado" + Fase
# "Fechado e ganho" + Data de ativação (mês da ativação); facilitada = G verdadeiro sem FID (mês da Confirmação 2.0 ou da venda).
import json, re, sys
from collections import Counter
t = open(sys.argv[1]).read(); d = json.loads(t[t.index('{'):]); d = d.get('content', d)
cols = []
for blk in d['sheets'][0]['data']:
    rd = blk.get('rowData', []); w = max((len(r.get('values', [])) for r in rd), default=0)
    for j in range(w): cols.append([((r.get('values') or [])[j].get('formattedValue', '') if j < len(r.get('values') or []) else '') for r in rd])
n = max(map(len, cols)); cols = [c + [''] * (n - len(c)) for c in cols]
hdr = [c[0] for c in cols]
assert hdr[0].startswith('ID da Oport') and hdr[7] == 'Status' and hdr[10] == 'FID' and hdr[13].startswith('Mês da Venda'), hdr
B, C, D, E, F, G, H, N, O, P, Q, S, T, AK = range(14)
rows = [[c[i] for c in cols] for i in range(1, n) if cols[0][i]]
full = [[r[B], r[C], r[D], r[E], r[F], r[G], r[H], r[Q], r[S], r[T], r[AK]] for r in rows]
json.dump(full, open('/tmp/a/vendas_full.json', 'w'), ensure_ascii=False)
json.dump({r[B]: [r[N], r[O], r[P], r[Q]] for r in rows}, open('/tmp/a/vendas_status.json', 'w'), ensure_ascii=False)
def d8(x):
    m = re.match(r'(\d+)/(\d+)/(\d+)', x or ''); return f"{int(m[1]):02d}/{int(m[2]):02d}/{m[3]}" if m else None
def ym(x):
    m = re.match(r'(\d+)/(\d+)/(\d+)', x or ''); return f"{m[3]}-{int(m[2]):02d}" if m and int(m[3]) < 2100 else None
SW, DD, PP, MM, ST = ['## SW'], ['## D'], ['## P'], ['## M'], ['## ST']
fid_l, fac = [], []
for r in rows:
    op, fid, conf = r[B], r[Q].strip(), d8(r[F])
    w = f"01/{conf[3:5]}/{conf[6:]}" if conf else "01/12/3799"
    SW.append(' '.join(x for x in [op, fid, conf, r[AK], w] if x))
    DD.append(f"{op} {re.sub(r'^.*EQUIPE\s+', '', r[S]).strip().upper()}"); PP.append(f"{op} {r[T]}"); MM.append(f"{op} {r[D]}")
    ST.append(f"{op} {r[N] or '-'};{r[O] or '-'};{(r[P] or '-').split()[0]};{'G' if r[G] == 'verdadeiro' else '-'};{'H' if r[H] == 'verdadeiro' else '-'}")
    if r[N] == 'Ativado' and r[O].lower().startswith('fechado e ganh') and ym(r[P]) and fid:
        fid_l.append(f"{fid.replace('.', '')}|{ym(r[P])}|C")
    elif r[H] == 'verdadeiro' and fid and r[N] != 'Distratado' and (ym(r[F]) or ym(r[AK])):
        # 19/12 (usuário): H "Venda Comercial?" verdadeiro + FID já é COMERCIAL (mês da Confirmação 2.0, senão da venda)
        fid_l.append(f"{fid.replace('.', '')}|{ym(r[F]) or ym(r[AK])}|C")
    if r[G] == 'verdadeiro' and not fid:
        dt = d8(r[F]) or d8(r[E])
        if dt: fac.append([f"{dt[6:]}-{dt[3:5]}", r[S], r[T], r[D], f"{dt[6:]}-{dt[3:5]}-{dt[:2]}"])
open('/tmp/a/vendas.txt', 'w').write('\n'.join(SW + DD + PP + MM + ST) + '\n')
open('/tmp/pas/vendas_fid.txt', 'w').write('\n'.join(fid_l) + '\n')
json.dump(fac, open('/tmp/pas/fac_lista.json', 'w'), ensure_ascii=False)
c = Counter(x[0] for x in fac); open('/tmp/pas/vendas_fac.txt', 'w').write(''.join(f'{a}|{b}\n' for a, b in sorted(c.items())))
print('vendas', len(rows), '| comerciais com FID', len(fid_l), '| facilitadas', len(fac), dict(Counter(r[N] for r in rows)))
