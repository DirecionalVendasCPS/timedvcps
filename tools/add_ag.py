import sys
novos=[l.split('|') for l in sys.argv[1:]]
with open('/tmp/agh10.txt','a',encoding='utf-8') as f:
    for _,n in novos: f.write(f'10/12/2026 Agendamento - Corretor(a) {n}\n')
with open('/tmp/a/ag_final.txt','a',encoding='utf-8') as f:
    for dt,n in novos: f.write(f'{dt} {n} 1\n')
with open('/tmp/cj10.txt','a',encoding='utf-8') as f:
    for dt,n in novos: f.write(f'10/12/2026 {dt[8:]}/{dt[5:7]}/{dt[:4]} {n}\n')
with open('/tmp/cja/linhas.txt','a',encoding='utf-8') as f:
    for dt,n in novos: f.write(f'{int(dt[8:])}/{int(dt[5:7])}/{dt[:4]}|F|{n}\n')
ss=open('/tmp/a/semanas.txt',encoding='utf-8').read().split('\n')
for _,n_ in novos:
    i=ss.index('## AG 2026-12-06'); j=i+1; ok=False
    while j<len(ss) and not ss[j].startswith('##'):
        if ss[j].rsplit(' ',1)[0].upper()==n_.upper():
            x,y=ss[j].rsplit(' ',1); ss[j]=f'{x} {int(y)+1}'; ok=True; break
        j+=1
    if not ok: ss.insert(i+1,f'{n_} 1')
open('/tmp/a/semanas.txt','w',encoding='utf-8').write('\n'.join(ss))
