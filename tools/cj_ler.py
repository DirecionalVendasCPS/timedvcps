import json,sys,collections,os
DIA=sys.argv[2] if len(sys.argv)>2 else '17/12/2026'
DD=DIA[:2]
import datetime as _dt
_d=_dt.date(int(DIA[6:]),int(DIA[3:5]),int(DIA[:2])); _d0=_d-_dt.timedelta(days=(_d.weekday()+1)%7)
BLOCO=f'## AG {_d0.isoformat()}'  # bloco da semana (domingo) do dia de criação
if DIA=='17/12/2026' and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'congelado','linhas17.txt')):
    # 21/12 16:29 (usuário): "voltar o resultado antigo" -> apuração do corujão 17/12 CONGELADA no estado de 21/12 10:06 (9 de 47).
    import shutil; base=os.path.join(os.path.dirname(os.path.abspath(__file__)),'congelado')
    shutil.copy(os.path.join(base,'linhas17.txt'),'/tmp/cja/linhas17.txt'); shutil.copy(os.path.join(base,'cj17.txt'),'/tmp/cj17.txt')
    print('corujão 17/12 congelado (21/12 10:06) — nada lido'); sys.exit(0)
d=json.load(open(sys.argv[1]))['content']['sheets'][0]['data']
A=[(r.get('values') or [{}])[0].get('formattedValue','') for r in d[0]['rowData']]
B=[[v.get('formattedValue','') for v in (r.get('values') or [])] for r in d[1]['rowData']]
rows=[(a,b) for a,b in zip(A,B) if a==DIA and len(b)>5]
import os
open(f'/tmp/cj{DD}.txt','a').close()
old=[l.rstrip('\n').split(' ',2) for l in open(f'/tmp/cj{DD}.txt') if l.strip()]
oc=collections.Counter((x[1],x[2]) for x in old); nc=collections.Counter((b[0],b[5]) for a,b in rows)
print(len(rows),'novos:',dict(nc-oc),'sumiram:',dict(oc-nc))
with open(f'/tmp/cj{DD}.txt','w') as f, open(f'/tmp/cja/linhas{DD}.txt','w') as g:
    for a,b in rows: f.write(f'{a} {b[0]} {b[5]}\n'); g.write(f'{b[0]}|{"T" if b[3]=="TRUE" else "F"}|{b[5]}\n')
def add(block,n,k=1):
    ss=open('/tmp/a/semanas.txt',encoding='utf-8').read().split('\n')
    i=ss.index(block); j=i+1
    while j<len(ss) and not ss[j].startswith('##'):
        x,y=ss[j].rsplit(' ',1)
        if x.upper()==n.upper(): ss[j]=f'{x} {int(y)+k}'; break
        j+=1
    else: ss.insert(i+1,f'{n} {k}')
    open('/tmp/a/semanas.txt','w',encoding='utf-8').write('\n'.join(ss))
with open(f'/tmp/agh{DD}.txt','a') as a, open('/tmp/a/ag_final.txt','a') as g:
    for (dt,n),k in (nc-oc).items():
        for _ in range(k):
            dd,mm,yy=dt.split('/'); a.write(f'{DIA} Agendamento - Corretor(a) {n}\n'); g.write(f'{yy}-{mm}-{dd} {n} 1\n'); add(BLOCO,n)
