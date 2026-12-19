import json,sys
# usage: dz_parse.py JSONFILE  -> updates /tmp/dez_raw.txt and /tmp/a/mes.txt with overrides
d=json.load(open(sys.argv[1]))['values']
ov={'Icaro':('0','0%'),'Mada':('1','100%'),'Bruno':('0','0%')}
new={}
for r in d:
    if r[0] in ('Aldinei','Icaro','Pina','Mada','Bruno','Debora'):
        v=r[2:]
        if r[0] in ov: v[-5],v[-1]=ov[r[0]]
        new[r[0]]=' '.join(v)
L=open('/tmp/dez_raw.txt').read().split('\n'); L=[(l.split(' ')[0]+' '+new[l.split(' ')[0]]) if l and l.split(' ')[0] in new else l for l in L]; open('/tmp/dez_raw.txt','w').write('\n'.join(L))
L=open('/tmp/a/mes.txt').read().split('\n')
L=[(' '.join(l.split(' ')[:3])+' '+new[l.split(' ')[1]]) if l.startswith('EQUIPE ') and l.split(' ')[1] in new else l for l in L]; open('/tmp/a/mes.txt','w').write('\n'.join(L))
print('ok',list(new))
