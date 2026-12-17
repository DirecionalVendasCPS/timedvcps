cd /home/claude/timedvcps
R="$1"
python3 tools/corujao_atualizar.py "$R" < /tmp/cj17.txt | sed -n 2,3p
python3 tools/sorteio_atualizar.py
python3 tools/corujao_analise.py "$R" --dias 2026-12-17 --ate 2026-12-20 --rotulo "Corujão 17/12 p/ 19-20/12" < /tmp/cja/linhas17.txt
REFRESH_PLANILHA="$R" python3 tools/agend_hoje.py < /tmp/agh17.txt | tail -1
python3 tools/visitas_atualizar.py "$R" /tmp/a/ag_final.txt < /tmp/a/real_final.txt >/dev/null
python3 tools/corretores_atualizar.py "$R" < /tmp/a/semanas.txt >/dev/null
python3 tools/conv_atualizar.py >/dev/null
python3 tools/carimbo.py "$R" >/dev/null
(python3 -m http.server 8765 >/dev/null 2>&1 &) ; sleep 1; rm -rf /tmp/pc && mkdir /tmp/pc && python3 tools/prints_corujao.py /tmp/pc >/dev/null 2>&1; ls /tmp/pc | wc -l; pkill -f "http.server 8765"
git add -A && git commit -qm "Corujão 17/12 ($R)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0172nLXY28TiKGBuvAfugnUo" && git push -q 2>&1 | grep -v agent-proxy; git log --oneline -1
python3 - << 'PY'
import json
t=open('corujao/competicao.js').read();c=json.loads(t[t.index('{'):t.rindex('}')+1])
g={}
for p in c['base']:
    x=g.setdefault(p['gv'],[0,0,0,0,[]]); x[0]+=1
    n=c['ag'].get(p['nome'],0); pr=c['prom'].get(p['nome'],0)
    if n: x[1]+=1; x[3]+=n
    if pr and n>=pr: x[2]+=pr; x[4].append(p['nome'].split()[0])
for k,(b,f,cu,a,q) in sorted(g.items(),key=lambda kv:(-(kv[1][1]+kv[1][2])/kv[1][0],-kv[1][3])): print(k,b,f,cu,a,round((f+cu)/b,2),q)
PY
