# Site do time Direcional Vendas Campinas: regras e estrutura

Documento de referência para manter ou refazer do zero o site
https://direcionalvendascps.github.io/timedvcps/ (repositório GitHub `DirecionalVendasCPS/timedvcps`, branch `main`, GitHub Pages).
Última revisão: 16/11/2026.

---

## 1. Visão geral

- Site estático (HTML + CSS + JS em um arquivo por página), visual "azul-noite" com fontes Big Shoulders Display (títulos) e Figtree (texto).
- Todos os números vêm de duas planilhas Google, alimentadas pelo **Data connector for Salesforce** (refresh automático a cada 4 horas):
  - **"Contadores do mes e corujão"** (id `1GwjDiSsr6kz7A3gthsE_UYhd6jkjnV7fJ07SdAz7gtk`)
  - **"BURDIM - Gestão Semanal - GVs - CAMPINAS"** (id `1UXpwAmmcEAyXSwLAyfyN04C1A0s8N7QN8p7cc3S0cpA`)
- Os dados ficam gravados dentro de cada página (bloco `const DADOS = {...}`). Scripts Python em `tools/` leem o texto das consultas às planilhas e reescrevem esses blocos.
- **Leitura das planilhas:** pelo Claude in Chrome (login do usuário), consultas gviz no formato
  `https://docs.google.com/spreadsheets/d/<ID>/gviz/tq?tqx=out:html&gid=<GID>&tq=<consulta>` + `get_page_text`.
  Um `navigate` por `browser_batch`. O `get_page_text` descarta células vazias (colunas ambíguas pedem consultas separadas).
- **Recarga automática** (`auto-refresh.js`, atributo `data-minutos` na tag): **2 horas** em gestão, ativações, corretores, vendas, conversão e visitas; **1 hora** em agendamentos e corujão; **sem recarga** na roleta e no calendário; página inicial 10 minutos (pedido de 19/11). Antes era tudo a cada 10 minutos (`auto-refresh.js`: busca a página e os scripts de dados sem cache e recarrega mantendo a rolagem).
- **Páginas com botão "Atualizar"** mostram "Atualizado em DD/MM às HH:MM" e "Próxima atualização". O botão copia um texto (ex.: "atualizar visitas") e abre a conversa do Claude.
- **Horário das atualizações automáticas (desde 19/11 18:00):** refresh da planilha às **18:00** e a cada 4 horas (02:00, 06:00, 10:00, 14:00, 18:00, 22:00); o site atualiza **5 minutos depois**: **02:05, 06:05, 10:05, 14:05, 18:05 e 22:05** (horário de Brasília). As páginas calculam a "Próxima atualização" com `HORAS = [2,6,10,14,18,22]` e minuto `5`. Aba nova "Corretores/TTI/CRECI" (gid 1001003) desde 19/11.

### Privacidade (regras do usuário)
- Nunca usar o token do Salesforce nem digitar credenciais.
- "base de corretores" e "base inativos" têm CPF, banco e contato: ler **só** as colunas necessárias. Publicar apenas nome, equipe/GR e **dia/mês** do aniversário (nunca o ano).
- Nunca publicar nome ou telefone de clientes.
- Histórico de credenciados publica só contagens, sem nomes.
- Não enviar mensagens no WhatsApp sem aprovação explícita. Não alterar as planilhas.

---

## 2. Planilhas, abas e colunas usadas

### Desde 17/11/2026: planilha única "Planilha Gestão CPS BURDIM - em atualização" (id `1l2j3_YLK64dBVYrdVCs0Bj_lx8hGM6Acqyb3JdPJOk0`)
Substitui as duas planilhas abaixo (as seções antigas ficam como referência).
| Aba | gid | Uso |
|---|---|---|
| Agendamentos | 344937023 | A criação, B GV, E Data, G comparecimento, H Visita Realizada, J corretor. Agendamentos criados no dia e corujão = linhas por A + J |
| Visitas | 1346363242 | I corretor, K Data |
| Pastas | 1317441261 | A criação, F corretor |
| OPs1°Sem / OPs2°Sem (nomes desde 19/11) | 2006625860 / 1837176060 | A criação, B imobiliária, C ID, Q corretor; no site é tudo "2026" (somar as duas abas) |
| Vendas | 0 | B ID, C GV, D empreendimento, E data venda, F Conf. 2.0, N Status, Q FID, S imobiliária, T corretor, AK mês da venda, AM mês da confirmação. Distratadas contam no total do mês |
| BaseAtivos (ex-Base de corretores) | 119436953 | A nome, L status, N nascimento, AI GR |
| BaseInativos (ex-Corretores inativos) | 707020357 | AA credenciamento, AD reativação, AF descredenciamento, AH motivo, AI GR, AJ GV |
- Vendas: `select B,Q,F,AK,AM` (+ blocos `B,C`, `B,T`, `B,D`) `where B is not null and (AK >= date '2026-09-01' or AM >= date '2026-09-01')`, mesmo formato do `vendas_atualizar.py`.
- Desde 18/11 existe a aba Auto Refresh Execution Log (A horário MM/DD/AAAA HH:MM:SS, linhas novas no topo; refresh a cada 4 h, ex.: 01:40, 09:40, 05:26). Aba Auxiliar_Vendas (A ID, B origem da conta, C GR). Ainda não existe: Calc_Data.
- **Sem Chrome:** dá para ler pelo conector Google Sheets (get_values), coluna por coluna; as abas vêm ordenadas da criação mais nova para a mais antiga. Nunca ler a coluna C (nome do cliente) do Agendamentos.
- Ainda não existem (o usuário vai criar): Calc_Data. Até lá a Gestão GRs/GVs fica parada, "Dados da planilha até" = horário da atualização manual e a verificação automática fica pausada.


### "Contadores do mes e corujão"
| Aba | gid | Colunas |
|---|---|---|
| agendamentos normal | 1595273579 | A data de criação, G horário agendado, H data de comparecimento, I visita realizada, K Assunto ("… - Corretor(a) NOME") |
| base de corretores | 232753372 | A nome, L status, N nascimento, AI GR (proprietário da conta) |
| base inativos | 752730205 | A nome, L status, AA Data Credenciamento, AD Data Reativação, AF Data Descredenciamento, AH Motivo, AJ GR |
| contador de vendas | 0 | A ID da oportunidade, D proprietário (GV), M empreendimento, P corretor, S FID, T Data Confirmação Venda 2.0, U mês da venda, W mês da confirmação |
| Auto Refresh Execution Log | (sheet=) | A horário do refresh, B aba |

### "BURDIM - Gestão Semanal - GVs - CAMPINAS"
| Aba | gid | Colunas |
|---|---|---|
| Oportunidades | 1177604036 | A data de criação, B imobiliária ("EQUIPE X"), C ID, Q corretor |
| Agendamentos | 885964070 | A criação, B GV, E Data (agendada), G comparecimento, H Visita Realizada (true/false), J corretor |
| Visitas | 636908934 | A código, I corretor, K Data |
| Pastas | 1699873178 | A criação, B nome da avaliação, F corretor |
| Vendas | 697354188 | A ID, D proprietário (GV), I data da venda, P corretor, Q venda comercial?, R facilitada, S FID, T mês da venda |
| Novembro/26 | (sheet=) | blocos "Meta por Gerente" e "Realizado Semanal" (por GV, semanas 01/11…06/12) |
| Calc_Data | (sheet=) | semanas (OPs AG VIS PAS VN), vendas por empreendimento e por origem |
| Auto Refresh Execution Log | (sheet=) | horário do refresh |

### Equipes
- **GRs:** Takeashi, Patricia (Paty) e Gustavo (Gustavo Moura).
- **GVs:** Aldinei, Ícaro, Pina → Takeashi · Mada (Madeleine Borges), Bruno (Bruno Miccoli), Sandro → Patricia · Débora → Gustavo (a equipe do Ivan foi para a Débora em 01/12/2026).
- **Corretor → GV:** `tools/gv.json`, conferido com a **coluna AK "Nome da conta" da BaseAtivos** ("DIRECIONAL VENDAS SPI – EQUIPE <GV>"), que é a fonte oficial desde 19/11 (ex.: Lincoln Farah é da Débora, não do Ivan). A cada atualização da base, comparar AK com o gv.json e corrigir. Quem não está lá aparece como **"A definir"**; para achar o GV, procurar o corretor na aba Oportunidades (coluna B "EQUIPE X") ou Agendamentos (coluna B). José Carlos de Faria = GV Pina (16/11).
- **BaseAtivos (desde 19/11):** inclui os GVs; coluna **D Atividade** = "Gerente de Vendas" separa os GVs (não contam como corretores; entram só nos aniversários). Rodar `base_atualizar.py gvs.txt < base.txt`. GRs e outras pessoas fora do relatório ficam em `tools/aniversarios_extra.json` (só dia/mês).
- **Corretores ativos:** status **Ativo** ou **Reativado** na "base de corretores" (53 em 14/11/2026). Quem tem movimento mas não está ativo aparece como "fora da base".

---

## 3. Páginas (da inicial à última)

### 3.1 Página inicial (`/index.html`)
- Título "Direcional Vendas Campinas", texto "Placares do time de Campinas. Toque para abrir."
- **9 quadros, 2 por linha, centralizados** (grade de 6 colunas a partir de 780px; `.nova-linha` começa cada linha; `.sozinho` centraliza o último quando fica sozinho na linha):
  1. Agendamentos Criados no Dia · 2. Placar do Corujão
  3. Visitas do Dia · 4. Conversão Visitas x Agendamentos
  5. Contador de Vendas · 6. Calendário Black November
  7. Gestão Semanal (GRs e GVs) · 8. Gestão Semanal dos Corretores
  9. Roleta do Stand
- Botão "Ligar som" com as músicas da campanha (`audio/o-piso-e-pouco.mp3`, `audio/nos-queremos-a-meta.mp3`).

### 3.2 Agendamentos Criados no Dia (`/agendamentos/`)
- Nome antigo "Agendamentos do dia" → **"Agendamentos criados no dia"** (título da página e quadro).
- **Fonte:** "Contadores", aba **agendamentos normal**; conta **todas as linhas criadas no dia** (data de criação, coluna A), agendamentos e visitas, cujo Assunto tem "Corretor(a) NOME".
- Hero com o total do dia, "X de 53 corretores agendaram hoje", ranking de corretores e **quadros por GR → GV → corretor**.
- **Quadros das equipes e corretores em ordem alfabética** ("A definir" sempre por último).
- **Calendário** para ver dias anteriores (toque num dia).
- **"Somar dias":** botão que permite marcar 2 ou mais dias e ver a soma (ex.: sábado + domingo). Soma **só os números desta página**. O endereço guarda os dias (`#2026-11-08,2026-11-09`). Não perde a opção de ver um dia só.
- Bloco "Atualizado em / Próxima atualização" + botão Atualizar.
- Nas quintas de corujão, o placar com promessas fica na página do Corujão.
- **Script:** `tools/agend_hoje.py < linhas.txt` (consulta `select A,K where K contains 'Corretor(a)' and A >= date 'ONTEM'`). Substitui inteiros os dias que aparecem.
- **Prints:** `tools/prints_agendamentos.py PASTA` → `agend-1-placar.png`, `agend-2-ranking.png`, `agend-3-gr-<gr>.png`.

### 3.3 Placar do Corujão (`/corujao/`)
- **Corujão** = dia de agendamentos (normalmente quinta-feira, o usuário avisa). Cada corretor **promete** no grupo do WhatsApp "Time Corretores Direcional Campinas" quantos agendamentos fará.
- Placar: **feito x prometido** por corretor, GV e GR; agendamentos contados pela data de criação (aba agendamentos normal).
- `corujao/datas.js` lista as datas (do calendário Black November) e o resultado de cada um (`feito`, `prometido`, `placar`, por GR). Cada placar salvo vira `corujao/AAAA-MM-DD.html`; `corujao/` mostra o mais recente. A página do dia mostra só a data.
- **Placar do dia (desde 19/11):** `DADOS.dia`, `DADOS.ate` (só valem agendamentos marcados até essa data, regra do grupo) e `DADOS.regra` (texto mostrado no topo). Promessas em `corretores` (nome da lista do grupo) e `equipe[].lista` liga ao corretor da base. Atualizar com `tools/corujao_atualizar.py "DD/MM/AAAA HH:MM" < linhas.txt` (gviz `select A,E,J where A = date 'DIA'`). Antes de montar um corujão novo, salvar o anterior como `corujao/AAAA-MM-DD.html`.
- **Prints do corujão:** `tools/prints_corujao.py PASTA` → `corujao-1-placar.png`, `corujao-2-corretores.png`, `corujao-3-grafico.png`, `corujao-4-extras.png` (se houver), `corujao-5-gr-<gr>.png`. Pedido de 19/11: em dia de corujão, gerar os prints a cada atualização e mandar na conversa.
- **Calendário do corujão (desde 19/11):** todo dia de corujão que já passou é clicável: o atual (`CORUJAO_ATUAL` em `corujao/datas.js`) abre `corujao/`, os anteriores com placar salvo abrem `AAAA-MM-DD.html`, os sem placar (05/11 e 10/11) abrem a comparação. `corujao_atualizar.py` grava feito/prometido/placar do dia em `datas.js`. Ao montar um corujão novo: salvar o anterior como `AAAA-MM-DD.html` e trocar `CORUJAO_ATUAL`.
- `corujao/comparar.html`: compara os corujões (agendamentos em cada um, resultado por GR).
- Próxima atualização = próxima data de corujão.

### 3.4 Visitas do Dia (`/visitas/`)
- **Mesma estrutura da página de agendamentos** (hero, calendário, Somar dias, ranking, quadros por GR/GV em ordem alfabética).
- **Fonte:** "Gestão Semanal", aba **Agendamentos**:
  - **Agendamentos (vermelho)** = linhas com a **Data (coluna E)** no dia (na página o termo é "agendamentos", não "agendadas").
  - **Realizadas (verde)** = dessas, as com **Visita Realizada (coluna H) = true**.
- Por GR, GV e corretor. Calendário mostra "realizadas/agendadas" por dia (inclui dias futuros com agendadas).
- **"Somar dias"** soma **só os números desta página** (não mistura com agendamentos).
- Corretores fora da base ativa aparecem em "Fora da base de corretores" (contam no total do dia).
- **Script:** `tools/visitas_atualizar.py "DD/MM HH:MM" agendados.txt < realizadas.txt`
  - agendados: `select E,J,count(A) where E >= date '2026-10-01' group by E,J`
  - realizadas: `select E,J,count(A) where E >= date '2026-10-01' and H = 'verdadeiro' group by E,J` (a coluna H às vezes vem como booleano e às vezes como texto: testar `H = true`; se não vier nada, usar `H = 'verdadeiro'`)
- **Prints:** `tools/prints_visitas.py PASTA` → `visitas-1-placar.png`, `visitas-2-ranking.png`, `visitas-3-gr-<gr>.png`.

### 3.5 Conversão Visitas x Agendamentos (`/conversao/`)
- **Fonte (desde 16/11/2026): a mesma da página Visitas do dia** — "Gestão Semanal", aba **Agendamentos** (antes era a aba "agendamentos normal" da "Contadores", pela data de criação).
- **Agendamentos** = linhas com a **Data (coluna E)** no período.
- **Visitas** = dessas, as com **Visita Realizada (coluna H) = true**.
- **Conversão = visitas ÷ agendamentos.**
- Só entram os **dias até hoje** (agendamentos para dias que ainda não chegaram ficam de fora).
- **Rankings de corretor, GV e GR ordenados por mais visitas realizadas**; empate → maior conversão; depois nome. Barras mostram as visitas; cartões mostram as visitas em destaque e a % embaixo.
- **Topo:** botão Atualizar no canto superior direito; **linha de meses Jan…Dez** ocupando a linha toda (mês inteiro; meses sem dados apagados).
- **Calendário por dia** (igual às páginas de agendamentos e visitas): cada dia mostra visitas/agendamentos (verde/amarelo); toque num dia para ver só aquele dia; **"Somar dias"** junta 2 ou mais dias; "ver o mês" volta ao mês. O endereço guarda a escolha (`#2026-10` ou `#2026-11-14,2026-11-15`).
- **Script:** `tools/conv_atualizar.py` — roda **depois** de `visitas_atualizar.py` e lê os dados de `visitas/index.html` (`agendados`, `dias`, `equipe`, `refresh`); grava `dias` e `meses` = {corretor: [agendamentos, visitas]}.

### 3.6 Contador de Vendas (`/vendas/`)
- Título "Meta de vendas de <mês>": **"Faltam X vendas"**, "Já foram N de META vendas no mês (%)", totais **Comercial (amarelo)** e **Facilitada (azul)**.
- **Fonte:** "Contadores", aba **contador de vendas** (vendas desde 2026-09).
- **Regras das vendas:**
  1. A venda conta no **mês da confirmação (W)** quando houver; senão no **mês da venda (U)**. (`01/12/3799` em W = sem confirmação.)
  2. O placar mostra o **mês vigente**; o calendário "Consultar outros meses" mostra os demais.
  3. **Comercial** = tem **FID (S)** **ou** **Data Confirmação Venda 2.0 (T)**.
  4. **Facilitada** = **FID e T os dois em branco** (regra corrigida em 14/11/2026; antes exigia os dois para ser Comercial).
- **Metas:** `DADOS.metas["AAAA-MM"]` por GV (novembro/26: Aldinei 3, Ícaro 3, Pina 1, Mada 12, Bruno 4, Sandro 1, Ivan 5, Débora 1 = **30**), tiradas da aba Novembro/26. `metasGerais` para meses sem divisão (outubro/26: 21 comerciais, com banner da campanha). Mês sem meta mostra só o total.
- Quadros "Quanto falta para cada equipe" e "Quem já vendeu no mês".
- Venda que já está na aba **Vendas** da planilha de gestão mas ainda não chegou ao contador: pode ser incluída manualmente em `/tmp/vendas.txt` com os mesmos campos (ID, datas, GV, corretor, empreendimento). **Conferir vendas novas pela data da venda (coluna I), não pelo número da oportunidade.**
- **Script:** `tools/vendas_atualizar.py < vendas.txt` com 4 blocos `## SW` (`select A,S,T,U,W`), `## D`, `## P`, `## M`, filtro `where A is not null and (U >= date '2026-09-01' or W >= date '2026-09-01')`.

### 3.7 Calendário Black November (`/calendario/`)
- **Calendário completo de 2026** com botões de mês (Jan…Dez). **Sempre 6 semanas**, como o calendário do Windows (dias de outros meses em cinza).
- Título "Black November CPS" em novembro; nos outros meses "Calendário CPS · Mês". Endereço guarda o mês (`#2026-11`).
- Tipos de atividade: Evento Black, Evento Stand, Corujão, Divulgação, Outra atividade.
- **"+ Adicionar atividade"** e **edição das atividades já publicadas** (toque na atividade → editar data/nome/tipo ou excluir; ✎ marca as alteradas): tudo fica salvo só no navegador. **"Copiar alterações"** gera um texto com NOVA / ALTERAR / EXCLUIR para mandar ao Claude, que aplica em `ATIVIDADES` no `calendario/index.html` e publica para todos.
- **🎂 Aniversariantes** do mês selecionado: corretores ativos (só dia/mês), vindos da base de corretores (`tools/base_atualizar.py`).

### 3.8 Gestão Semanal dos GRs e GVs (`/gestao/`)
- Painel de cada GR e GV contra a meta: cartões de métrica (OPs, AG, VIS, PAS, Vendas) com realizado, meta, % do mês e % do esperado até a semana (No ritmo ≥100%, Atenção ≥70%, Abaixo), semana a semana, **funil de conversão do mês** (com premissas 50% / 33% / 40% / 25%), **Ranking dos GVs** (toque filtra) e "Últimas 6 semanas · equipe toda", vendas por empreendimento e por origem.
- Filtros por GR e GV. Texto do topo em duas linhas.
- **Canto superior direito:** botão **"Histórico de credenciados e descredenciamentos 2026 →"**, botão Atualizar e "Atualizado em / Próxima atualização".
- **Ranking dos GVs cabe no quadro sem barra de rolagem** (tabela `table-layout:fixed`; no computador o ranking fica um pouco mais largo que o funil).
- **Fonte:** "Gestão Semanal", abas **Novembro/26** (bloco "Realizado Semanal", 5 semanas: 01/11, 08/11, 15/11, 22/11, 29/11) e **Calc_Data** (tendência, empreendimentos, origens). Metas no bloco "Meta por Gerente".
- **Regra das vendas migradas:** vendas de meses anteriores lançadas em **10/11** **não contam** na semana de 08/11. Hoje: **10 da Mada e 2 do Bruno** (antes eram 11 + 2). Mesmo desconto na tendência.
- **Script:** `tools/gestao_atualizar.py "DD/MM HH:MM" mes.txt < calc.txt`. Para um novo mês: nova aba (ex.: Dezembro/26), novas semanas em `SEMANAS_ATUAL`, `MES_ATUAL` e novas metas.
- **Linha dos meses de 2026** (Jan…Dez, largura toda, abaixo do título; 6 colunas no celular): mês atual = `DADOS`; meses anteriores = `const HISTORICO` (Jul, Ago, Set e Out/26 habilitados; meses sem aba ficam apagados). Link direto: `/gestao/#2026-10`.
  - Cada mês usa a própria aba (Julho/26, Agosto/26, Setembro/26, Outubro/26) com os GVs e GRs daquele mês (ex.: Rodney com Luciano, Francisco, Vanessa, Feitosa). Semanas = semanas do cabeçalho com dias do mês; semanas finais sem números são descartadas.
  - Mês fechado: "esperado" = meta inteira do mês; textos dizem "(mês fechado)". Julho e agosto não têm vendas por semana na planilha.
  - "Últimas 6 semanas", empreendimentos e origens não mudam com o mês.
  - Script: `tools/gestao_historico.py PASTA` (um `AAAA-MM.txt` por mês, montado do get_page_text da aba). Ao virar o mês, o mês que fechou entra no HISTORICO.

### 3.9 Histórico de credenciados e descredenciamentos 2026 (`/gestao/ativacoes.html`)
- Termos: **"Credenciados"** (nunca "Ativados" ou "Contratações") e **"Descredenciados"**.
- **Fonte:** "Contadores", aba **base inativos** + base de corretores. Só contagens, sem nomes.
  - Entrada = Data Credenciamento (AA) ou, se mais recente, Data Reativação (AD).
  - Saída = Data Descredenciamento (AF), com Motivo (AH).
  - **Ativos no fim de cada mês** = ativos de hoje (53), voltando mês a mês (menos quem entrou, mais quem saiu).
- Gráfico de linha mês a mês: credenciados para cima, descredenciados para baixo, **barras do saldo com o valor (positivo ou negativo, amarelo)** e o número de ativos de cada mês.
- **Credenciados por GV e por GR (verde)**, **Motivos**, **Descredenciados por GV e por GR**.
- Nos gráficos por GV/GR **só GVs e GRs ativos**; nos demais gráficos entram todos (dinâmica ativos x inativos).
- GV de quem saiu vem da aba Oportunidades da gestão; sem oportunidade em 2026 = sem GV.
- Atualização manual (dados em `DADOS` da página).

### 3.10 Gestão Semanal dos Corretores (`/corretores/`)
- **Funil de 1 venda no mês, por corretor:** **60 OPs → 30 AG → 10 VIS → 4 PAS → 1 venda**.
- **Barra "Possibilidade de 1 venda" (0–100%)** = OPs 10% + AG 20% + VIS 30% + PAS 40%, proporcional ao quanto fez de cada etapa (máximo 100% por etapa):
  `chance = Σ peso × min(1, feito / funil)`.
- A **mesma regra vale para quem já vendeu** (não vira 100%); a venda aparece na coluna extra **"Venda no mês"**.
- Ranking ordenado por chance, depois vendas, pastas, visitas…; embaixo do nome, os números da semana atual.
- Só **corretores ativos** da base de corretores. Vendas = as mesmas do Contador de Vendas.
- Semanas do mês: a 1ª começa no dia 1, as outras em cada domingo; terminam no domingo seguinte (ou no dia 1 do mês seguinte).
- **Fonte:** "Gestão Semanal": OPs (Oportunidades, `select Q,count(C)` por semana), AG (Agendamentos, `select J,count(A)` por criação), VIS (Visitas, `select I,count(A)` por K), PAS (Pastas, `select F,count(B)`).
- **Script:** `tools/corretores_atualizar.py "DD/MM HH:MM" < semanas.txt` (blocos `## OPS|AG|VIS|PAS AAAA-MM-DD`).

### 3.11 Roleta do Stand (`/roleta/`)
- Último quadro da página inicial (sozinho na linha, centralizado). Conta **quantas vezes cada corretor esteve na roleta presencial** do stand Cores da Mata (Mangará).
- **Fonte:** fotos das folhas "Roleta" postadas no grupo do WhatsApp **GRUPO CAMPINAS GERAL** (uma folha por GR: Takeashi, Patricia, Gustavo Moura), até 15 min depois de cada roleta. Seg a sex: **8:45 e 13:45**; sáb, dom e feriados: **só 8:45**. Como o Chrome bloqueia a leitura do WhatsApp Web, o usuário manda as fotos na conversa.
- Cada nome escrito na folha = 1 presença naquela roleta (data + turno). Duas tabelas na folha: **"Equipe Squad"** e **"Corretores fora do squad"**. A parte abaixo do risco "Tarde" é a roleta das 13:45.
- **Fora do squad sem turno escrito:** decidir pela foto. Se o nome só aparece na foto da tarde, conta na tarde.
- Nomes ligados à base de corretores pelo CRECI e pelo GV (ex.: Rose = Roseli Martim Tibiriça, Teca = Teresinha Aparecida Crivelaro Lopes, Lucy = Luciane, Laionna/CRECI 301749 = Layane Bispo). **GV e GR vêm da base**, não do que está escrito na folha.
- Fotos repetidas ou versões anteriores da mesma folha contam uma vez só.
- Página: abre no **último dia com folha**; título **"Corretores no dia"** (no mês: "Corretores no mês"); quadro **% da base que veio ao stand** = corretores ativos presentes no dia ÷ corretores ativos da base (no mês, média dos dias com roleta). Número grande = **corretores diferentes que participaram** (não o número de presenças), com quantos foram de manhã e à tarde; calendário mostra corretores por dia, com **"Somar dias"** (junta 2 ou mais dias, ex.: sábado + domingo; conta corretores diferentes nos dias somados; % = média por dia; endereço `#2026-11-16,2026-11-17`); calendário por dia, resumo, ranking, **tabela "No squad" e tabela "Fora do squad"** (corretor, GV·GR, manhã, tarde, total), presenças por GR/GV (quem não foi em cinza) e "Listas registradas".
- **Fluxo pedido pelo usuário:** ele sobe as fotos das folhas na conversa → apurar os nomes, publicar na página → gerar os prints com `tools/prints_roleta.py PASTA` (`roleta-1-placar.png`, `roleta-2-squad.png`, `roleta-3-grs.png`, `roleta-4-listas.png`) e mandar para ele; ele mesmo repassa no grupo **"DV - GR Campinas"** (GRs) e no grupo **"Time Corretores Direcional Campinas"**.
- Dados em `const REGISTROS` (`{data, turno: "M"|"T", gr, squad: [...], fora: [...]}`) no `roleta/index.html`; equipe copiada da página de visitas.

### 3.12 Pasta de prints (`/prints/`)
- Imagens publicadas para abrir no Chrome e copiar (`prints/ver.html?g=<gr>` mostra um print).

---

## 4. Ordem de atualização ("atualizar tudo")
1. `base_atualizar.py < base.txt` (ativos, GR, aniversários; `select A,L,N,AI where A is not null`)
1b. **Aniversários só de ativos (pedido de 02/12/2026, SEMPRE):** ler `BaseAtivos!A2:A200` (só a coluna A, nomes) → /tmp/a/ativos.txt e rodar `python3 tools/aniv_filtrar.py /tmp/a/ativos.txt`. Tira do calendário quem ficou inativo; ficam só os ativos da BaseAtivos (corretores e GVs) e as pessoas de `tools/aniversarios_extra.json` (GRs, Comercial, manuais). Corretor inativo nunca pode aparecer no calendário de aniversários.
2. `agend_hoje.py < agend.txt`
3. `vendas_atualizar.py < vendas.txt`
4. `visitas_atualizar.py "DD/MM HH:MM" agendados.txt < realizadas.txt`
5. `conv_atualizar.py` (depois das visitas; usa os dados da página de visitas)
6. `corretores_atualizar.py "DD/MM HH:MM" < semanas.txt`
7. `gestao_atualizar.py "DD/MM HH:MM" mes.txt < calc.txt`
8. Conferir as páginas com o playwright (sem erros de JS), `git commit` e `git push`.

## 5. Tarefa programada
- **Desde 17/11/2026:** uma verificação encadeada (send_later, presa a esta conversa) que lê o **Auto Refresh Execution Log** da planilha nova. Achou refresh novo → "atualizar tudo" e agenda a próxima para refresh + 4h05; não achou → confere de novo em 10 min; aba do log ainda não existe → confere em 30 min; sem Chrome conectado → avisa e tenta em 30 min.
- Precisa do Chrome do usuário ligado com a extensão.

## 6. Prints para o WhatsApp
- Pedidos: **"prints das visitas"**, **"prints dos agendamentos"**, **"prints do corujão"**.
- Fluxo: atualizar os dados → gerar os prints (PNG nítido, alta qualidade) → **mostrar para o usuário validar** → depois do ok, enviar pelo **WhatsApp Web**: abrir a imagem no Chrome, **Ctrl+C**, colar com **Ctrl+V** na conversa e enviar.
- Destinos:
  - Grupo **"Time Corretores Direcional Campinas"**: prints do time (placar/total e ranking; no corujão também o gráfico).
  - No privado, cada GR o seu: **"GR Paty"** (Patricia), **"GR Takeashi"**, **"GR gustavo moura"** (Gustavo).
- Nunca enviar sem o ok do usuário.

## Linha "Dados da planilha até" (todas as páginas com botão Atualizar)
- Cada página mostra: Atualizado em (momento em que o site foi atualizado), **Dados da planilha até** (horário do último refresh da planilha, do "Auto Refresh Execution Log") e Próxima atualização.
- **Pedido do usuário (23/11):** em TODA verificação (automática ou manual), mesmo sem nenhum dado novo, carimbar todas as páginas para ficarem iguais: `python3 tools/carimbo.py "DD/MM/AAAA HH:MM"` (hora do último refresh do log; se o log não mudou, a mesma hora). Atualiza Atualizado em + Dados da planilha até em agendamentos, visitas, corretores, gestão, conversão e vendas (o corujão fica com o horário do dia do corujão). Depois commit e push.
- Rodar os scripts com `REFRESH_PLANILHA="DD/MM/AAAA HH:MM"` (agend_hoje, vendas_atualizar); visitas, corretores e gestão recebem o horário no 1º argumento. Agendamentos e Vendas usam o log da planilha "Contadores"; Visitas, Conversão (copia da página de visitas), Corretores e Gestão usam o da planilha de Gestão.

## Corujão — páginas de dias passados e comparativo por GR
- Todo dia de corujão já passado é link no calendário. 12/11 e 19/11 têm placar de promessas; 05/11 e 10/11 (corujao/2026-11-05.html e 2026-11-10.html) não tiveram lista de promessas: a página mostra só os agendamentos criados no dia (modo `SEM`, ativado quando `DADOS.corretores` está vazio). Em datas.js esses dias têm `pagina: true`.
- Páginas de dias passados mostram "corujão encerrado" em vez da próxima atualização.
- O quadro "Por GR" do comparar.html usa `gr` de datas.js. No dia do corujão, tools/corujao_atualizar.py preenche `gr: {GR: [feito, prometido]}` a cada atualização (promessas pela lista; extras pela base). Corretor fora da base ativa entra só no total.
- Cores do corujão (todas as páginas): verde só para quem bateu a promessa (feito ≥ prometido); amarelo para quem está na lista e ainda não bateu (inclusive 0); azul para quem agendou fora da lista; vermelho para quem não colocou o nome.

## Recarregar ao publicar
- auto-refresh.js também confere versao.json a cada minuto; quando muda (cada commit publicado), a página recarrega na hora. Os intervalos continuam (2 h / 1 h). Roleta e calendário não têm o script e nunca recarregam sozinhos.
- versao.json é gravado pelo hook .git/hooks/pre-commit (local). Se o repositório for clonado de novo, recriar o hook: `printf '{"v": "%s"}\n' "$(date -u +%Y%m%d%H%M%S)" > versao.json; git add versao.json`.

## BaseAtivos — colunas novas (desde 19/11 21:49)
- Entraram L "Camiseta" e N "Origem"; as colunas seguintes andaram. Agora: A nome, D Atividade, E CRECI, M Status Corretor, O Data de nascimento, AI GR (Gerente), AL "Nome da conta" (= GV). P em diante tem CPF/RG/contato/banco: não ler.
- **Atualização da base (25/11, pedido do usuário):** a coluna D agora marca "Captador"/"Captador Recruta+" para a maioria dos corretores, então ela só serve para separar os **Gerentes de Vendas**. Corretores ativos = **todas** as linhas da BaseAtivos menos os GVs (o usuário confirmou em 25/11: 8 gerentes + 55 corretores; Márcia e Vanessa contam como corretoras). GR = coluna **AJ** (proprietário da conta), GV = coluna **AL**. Montar /tmp/a/base_ativos.txt ("NOME STATUS dd/mm/aaaa GR") e /tmp/a/gvs_ativos.txt e rodar `base_atualizar.py /tmp/a/gvs_ativos.txt < /tmp/a/base_ativos.txt`; depois acertar a EQUIPE de roleta/dados.js (quem saiu da base e ainda vai ao stand vai para FORA_BASE) e rodar corretores_atualizar.py. Em 25/11: 54 ativos; saíram Benedito, Marli, Mayara e Marlene; entraram Ademir Renaldini (Débora) e José Eleno (Pina).

## Roleta — período integral
- Em feriado a roleta é uma só, "integral": REGISTROS com turno "I" (conta como 1 roleta; coluna "Int." nas tabelas; barra verde no ranking). Ex.: 20/11/2026.
- Apelido "Teco" = Teresinha Aparecida Crivelaro Lopes (CRECI 92.720).
- "Rose" ou "Rose T" = Roseli Martim Tibiriça (GV Ícaro); "Roseli" = Roseli Sampaio Bastos Ferreira (GV Ivan).

## Visitas realizadas — fonte
- Conferir SEMPRE a aba Visitas (I corretor, K data do comparecimento): ela recebe as visitas do dia antes da coluna H do Agendamentos ser marcada (ex.: 20/11 às 09:49, Visitas tinha 2 e H ainda 0). Não ler a coluna C da Visitas (nome do cliente).

## Roleta — dados e listas por semana (21/11)
- Os dados da roleta (ATUALIZADO, REGISTROS, EQUIPE, FORA_BASE) agora ficam em roleta/dados.js, usado por roleta/index.html e roleta/semana.html. Novas folhas: editar roleta/dados.js (e subir o ?v= do dados.js nas duas páginas).
- "Listas registradas" na página da roleta mostra uma linha por semana de trabalho (segunda a domingo); clicando abre roleta/semana.html#AAAA-MM-DD (segunda), com as folhas de todos os dias, navegação entre semanas e link "Ver o placar da semana".
- Escala de domingo dos GRs no calendário da roleta: ESCALA_DOM em roleta/index.html (início 22/11/2026, ordem Paty → Take → Guga, repetindo a cada domingo). O calendário mostra "GR Paty/Take/Guga" no quadradinho do domingo e a lista dos domingos do mês embaixo; dá para avançar até dezembro.

## Análise de Presença no Stand (roleta/analise.html) — publicada em 21/11
- Botão amarelo "Análise de Presença no Stand →" no cabeçalho da roleta. Página com senha (só o hash SHA-256 no código; liberação vale enquanto a aba estiver aberta; noindex). A senha não fica escrita no repositório.
- Faixas por nº de roletas (folhas) em que o nome aparece: 8 ou mais, 5 a 7, 3 a 4, 1 a 2, zero. Resultados vêm de corretores/index.html (semanas que cobrem o período da roleta) e vendas do mês.
- Regra do usuário: mínimo de 5 roletas de segunda a sexta habilita o corretor do squad para a roleta de sábado (a mais concorrida); a página lista habilitados e "quase lá" (3–4).
- Calendário na página: Dia (com "+ Somar dias"), Semana (segunda a domingo, padrão) e Mês; endereço guarda a escolha (#AAAA-MM, #sAAAA-MM-DD, #dias). Resultados são semanais (domingo a sábado) e só contam a partir do início da roleta; o selo "habilita o sábado" só aparece no modo Semana.
- Atualiza sozinha: lê roleta/dados.js e a página Corretores; não precisa mexer nela a cada atualização.

## Print gestão semanal GR (25/11)
- Quando o usuário pedir "print gestao semanal GR": `python3 tools/prints_gestao_gr.py /tmp/pg` gera 1 imagem por GR (Takeashi, Patricia, Gustavo) da página gestao/, do topo até a linha "Funil de conversão do mês" + "Ranking dos GVs", com o filtro de GR aplicado. Enviar as 3.

## Facilitada Migrada (25/11, pedido do usuário)
- Venda sem FID cuja Data Confirmação Venda 2.0 (T no contador / F na aba Vendas) é de mês anterior ao mês da venda (U): vira "Facilitada Migrada" no mês da venda. Conta no total da meta (caixa roxa, Faltam e "Já foram X de 30") e aparece só na última seção "Facilitadas Migradas"; NÃO entra em "Quanto falta para cada equipe" nem em "Quem já vendeu no mês". Os meses anteriores (set/out) continuam como estavam. vendas_atualizar.py calcula sozinho (array DADOS.migradas).

## Galeria (galeria/)
- Fotos e GIFs que o usuário manda para "guardar na galeria": copiar para galeria/arquivos/ (ou usar o caminho já existente no site) e acrescentar uma linha em galeria/midia.js (arquivo, nome, tipo gif|foto, data). Subir o ?v= do midia.js no index da galeria.

## Lembrete da roleta (pedido do usuário 27/11)
- Em toda atualização automática, conferir em roleta/dados.js se a roleta do dia já foi registrada:
  - dias úteis: depois das 14:05 deve existir turno "M" de hoje; depois das 18:05 deve existir turno "T" de hoje;
  - sábado/domingo/feriado: depois das 14:05 deve existir turno "I" de hoje.
- Faltando algum, avisar o usuário aqui no Claude na mensagem final da atualização (ex.: "Falta subir a roleta da tarde de hoje (27/11)"). Também avisar se o dia anterior ficou sem algum turno.
- Não mandar nada pelo WhatsApp; o aviso é só aqui.

## Corujão: meta batida
- Quando o total feito >= total prometido, a página do corujão troca a corujinha pelo GIF galeria/arquivos/corujinha-chave-na-mao.gif (automático no JS das páginas do corujão; ao criar página nova a partir do index, a regra já vem junto).

### Post de aniversariantes do mês (WhatsApp)
- Pedido de 30/11: `python3 tools/aniversariantes_post.py MES PASTA` gera `aniversariantes-MM.png` (1080x1350) e `aniversariantes-MM.txt` (texto pronto) a partir da lista ANIVERSARIOS do calendário. Mandar os dois na conversa; o usuário posta.

### Saída do GV Ivan (pedido de 01/12/2026)
- O GV Ivan de Aguiar Nascimento saiu (removido de tudo a partir de 01/12: aniversário tirado do calendário; `SAIRAM` em base_atualizar.py impede que ele volte pela base). A partir de 01/12/2026 a equipe dele fica com o **GR Gustavo**, que passa a aparecer também como gestor (GV) desses corretores: Ana Paula, Daniel, Larissa, Marcelo, Rickelle, Roseli Sampaio, Taíssa.
- Feito: `tools/gv.json` (Ivan → Gustavo) e a lista de corretores (`gv: "Gustavo"`) em agendamentos, corretores, visitas, conversão, roleta (EQUIPE) e corujão atual. Corujões arquivados de novembro ficam como estavam.
- Vendas: venda do proprietário Ivan com mês ≥ 2026-12 entra como equipe "Gustavo" (vendas_atualizar.py); novembro e antes continuam "Ivan".
- **Atualização 02/12/2026:** o usuário mandou seguir a planilha: a equipe do Ivan foi para a **GV Débora** (GR Gustavo). Trocado `gv: "Gustavo"` → `"Débora"` em tudo (gv.json, páginas, roleta EQUIPE, vendas ≥ 2026-12, ativações ≥ 2026-12). Gustavo continua só como GR. As linhas acima sobre "Gustavo como GV" ficam só como histórico.
- Gestão semanal: novembro (aba Novembro/26) fica com "Ivan". Quando a aba Dezembro/26 for configurada, a linha "EQUIPE IVAN AGUIAR" (ou a que vier no lugar) entra como gv "Gustavo", gr "Gustavo", e a meta de dezembro vai para "Gustavo". Ativações de 2026-12 em diante idem.

### Corujão: qual corujinha aparece (pedido de 02/12/2026)
- Em andamento (até a data `ate` do corujão): GIF do celular ou do headset (o que a página já usa).
- Meta batida (feito ≥ prometido): `galeria/arquivos/corujinha-chave-na-mao.gif`.
- Prazo encerrado sem bater a meta: `galeria/arquivos/corujinha-nao-bateu-meta.gif` (também está na galeria).
- A troca é automática no JS das páginas do corujão (atual e arquivadas). Em 02/12 o `src` fixo de 12/11, 19/11 e do corujão atual (corujinha 27/11) virou o "não bateu"; ao abrir um corujão NOVO em corujao/index.html, voltar o `src` do img.owl para corujinha-celular.gif ou galeria/arquivos/corujinha-headset.gif.

### Gestão dos corretores: meses separados (pedido de 02/12/2026)
- corretores/index.html tem calendário de meses no topo + "Comparativo por mês". Cada semana (domingo) entra no mês da quinta-feira dela (maioria dos dias): semana 29/11 → dezembro. Vendas por mês vêm do Contador (DADOS.vendas = {"AAAA-MM": {nome: n}}), SEM as facilitadas migradas de meses anteriores.
- Para isso o semanas.txt precisa manter TODAS as semanas (não apagar semanas antigas). Setembro/outubro não têm dados semanais.
- Endereço com #AAAA-MM abre direto o mês.

### Gestão dos GVs em DEZEMBRO (virada feita em 02/12/2026)
- gestao/index.html: MES_ATUAL = "2026-12", SEMANAS_ATUAL = 29/11, 06/12, 13/12, 20/12, 27/12 (a aba Dezembro/26 começa na semana de 29/11). Novembro foi para HISTORICO["2026-11"] (5 semanas 01/11–29/11, metas e realizado de novembro).
- Metas de dezembro (aba Dezembro/26, colunas "Total Mês" e "Meta Vendas"): Aldinei 120/60/20/8/2, Ícaro 120/60/20/8/2, Pina 60/30/10/4/1, Mada 480/240/80/32/8, Bruno 240/120/40/16/4, Débora 60/30/10/4/1. Sem Ivan e sem Sandro.
- Atualização: ler 'Dezembro/26'!A25:AY34 (Realizado Semanal; linhas com nome) → /tmp/a/mes.txt no formato "Realizado Semanal\n<linha com os valores separados por espaço>\nMeta GRs" e rodar `gestao_atualizar.py "DD/MM/AAAA HH:MM" /tmp/a/mes.txt < /tmp/a/calc.txt` (+ reaplicar vn da HEAD). A regra das vendas migradas (Mada 10, Bruno 2) só vale para novembro.
- Calc_Data: a semana 29/11 é a 1ª de dezembro; em 'Dezembro/26' a OPs da semana fica na coluna E.

### Só ativos nas listas de equipe (pedido de 02/12/2026)
- Corretor inativo sai das listas de equipe (roleta EQUIPE, agendamentos, visitas, conversão, corretores, corujão atual) e do calendário de aniversários. Em 02/12 saíram: Luciane, Ana Paula, Daniel, Rickelle, Taíssa, Elton. Entrou Antonio Duarte Lobo Neto (Débora/Gustavo).
- GV Sandro não está mais ativo: Márcia Regina é da GV **Bruno** (corrigido pelo usuário em 03/12; a BaseAtivos AL ainda dizia Mada — manter Bruno). Toda a equipe do ex-GV Ivan = **Débora**.
- **Bug de 02/12:** usar Python (não `perl -pi` com acento) para trocar texto com acento — o perl gravou "DÃ©bora" e a roleta mostrou duas Débora.

### Corujão de 03/12/2026 (quinta, p/ 05/12)
- 27/11 arquivado em corujao/2026-11-27.html; corujao/ = 03/12, `ate` 06/12 (domingo, mesma regra dos anteriores), 17 promessas = 35 agendamentos.
- Rose = Roseli Martim Tibiriça (Ícaro/Take); Ana Lu = Ana Lucia Menezes de Paula; Teca = Teresinha; Fábio = Fabio Carlo da Silva.
- Atualizar com `tools/corujao_atualizar.py` (Agendamentos A,E,J criados em 03/12) em cada atualização do dia e mandar os prints (`tools/prints_corujao.py`).

### Competição GVs × GRs no corujão (pedido de 03/12/2026)
- Página corujao/competicao.html (botão 🏆 "GVs × GRs" fixo no canto superior direito do placar). Dados em corujao/competicao.js, gerado pelo `tools/corujao_atualizar.py` (não editar à mão).
- % = corretores da equipe com ≥1 agendamento criado no dia do corujão (visita até `ate`) ÷ corretores ativos da equipe (lista equipe do corujão = BaseAtivos sem gerentes) — regra corrigida pelo usuário em 03/12 14:47: ganha quem tiver MAIS CORRETORES agendando. Desempate: total de agendamentos. Maior % de GV leva R$ 200; maior % de GR leva R$ 200.
- 03/12: o usuário faz refresh da planilha a cada 1 h → conferir e publicar de hora em hora (xx:10) até 22:05.

## Análises do Corujão (pedido de 03/12/2026 23:39)
- Página `corujao/analise.html` (ícone 📊 "Análises do Corujão" abaixo do 🏆 no placar), mesma senha da Análise de Presença da roleta (hash; sessionStorage `analise_ok`).
- Para cada agendamento **criado no dia do corujão** com visita até `ate` (domingo): virou visita? = coluna **H (Visita Realizada)** da aba Agendamentos. Conversão = visitas ÷ agendamentos válidos. Por dia, por GR, por GV e por corretor (com cada agendamento: ✓ visita, ainda vai acontecer, ✗ data passou sem visita, riscado = fora do prazo).
- Dados: ler `Agendamentos!A2:A300` e `Agendamentos!E2:J300` (NUNCA a coluna C); pegar as linhas com A = dia do corujão → `/tmp/cja/linhas.txt` ("d/m/aaaa|T ou F|NOME", com E, H, J) → `python3 tools/corujao_analise.py "DD/MM/AAAA HH:MM" < /tmp/cja/linhas.txt` → `corujao/analise.js`. Conferir que o total bate com o placar.
- Rodar em toda atualização até o fim do prazo (`ate`) + 1 dia, porque a coluna H é marcada depois da visita.
- 03/12 23:49: a página mostra também os corujões de **fim de semana** de novembro (botões no topo + tabela comparativa): 05/11 (até 08/11), 12/11 (até 15/11), 19/11 (até 22/11) e 26+27/11 juntos (até 29/11). O de 10/11 (p/ 11/11) fica de fora — usuário ainda vai decidir. Os de novembro já estão fechados (não precisam ser rodados de novo). Novo corujão de fim de semana: `--dias AAAA-MM-DD[,AAAA-MM-DD] --ate AAAA-MM-DD --rotulo "..."`; sem essas opções o script usa o corujão atual do placar.
- Conferido em 03/12: a coluna H (Visita Realizada) bate 100% com a aba Visitas nos 4 fins de semana de novembro.
- 04/12 09:58: os botões (🏆 GVs × GRs e 📊 Análises) saíram do canto fixo (cobriam o "Atualizar") e viraram uma barrinha pequena no topo da página, à direita. Cada placar de corujão de fim de semana (05, 12, 19, 26, 27/11 e o atual) tem o seu 📊 Análises, que abre `analise.html?c=AAAA-MM-DD` mostrando SÓ aquele corujão (sem os botões de troca e sem o comparativo; 26 e 27/11 abrem o 26+27). O do placar atual usa DADOS.dia sozinho. Corujão de 10/11: sem botão (usuário ainda vai decidir). Ao arquivar um corujão, manter a barrinha com o 📊 (o 🏆 só no atual).
- 04/12 10:09: a análise de cada dia (`analise.html?c=…`) NÃO mostra comparativo nem botões de dias; tem o botão "📊 Análise geral". A Análise geral (`analise.html` sem ?c) mostra só a lista dos corujões de fim de semana, do mais recente para o mais antigo; tocar numa linha abre a análise daquele corujão.
- 04/12 16:48: calendário ganhou janeiro/2027 (botão "Jan/27"). Os meses abertos ficam na lista `CAL` em calendario/index.html; para abrir fev/2027 etc., acrescentar lá. A escala de GR aos domingos continua o rodízio Paty → Take → Guga.

## Pastas (AC) — pedido de 05/12/2026 17:10
- Página `pastas/` (painel na página inicial no lugar do Contador de Vendas; o contador desceu para a linha de baixo).
- Fonte: aba **Pastas**, SÓ colunas A (data), B (Nome da Avaliação de crédito = AC-xxxx) e Q (Status Análise Banco). NUNCA ler/publicar D (nome do cliente) nem J–O (valores, renda) nem I (justificativa).
- Como ler tudo de uma vez: `get_spreadsheet` com includeGridData, ranges ["Pastas!A1:B1000","Pastas!Q1:Q1000"] e fields ["sheets.data.rowData.values.formattedValue"] (o resultado vai para arquivo) → linhas "d/m/aaaa|AC-...|status" → `python3 tools/pastas_atualizar.py "DD/MM/AAAA HH:MM" < pastas.txt` → pastas/dados.js.
- Status: "Análise aprovada" = aprovada; "Análise reprovada" = reprovada; "rascunho" ou vazio = rascunho; qualquer outro (enviado/em análise) = enviado p/ análise. % aprovação = A ÷ (A + R).
- Atualizar em toda rodada automática (junto com o bloco PAS).
- 05/12 17:26: as listas da página Pastas viraram 2 tabelas (Aprovadas / Reprovadas) com: data, AC (B), FID (C), imobiliária/equipe (E), corretor (F), empreendimento (G), correspondente (H), valor compra e venda (J), renda apurada (K) e financiamento (L). O usuário pediu tudo MENOS a justificativa (I); o nome do cliente (D) NUNCA. Leitura: get_spreadsheet com ranges ["Pastas!A1:C1000","Pastas!E1:H1000","Pastas!Q1:Q1000"] e depois ["Pastas!B1:B1000","Pastas!J1:L1000"] (casar pela AC) → linhas "d/m/aaaa|AC|status|FID|imob|corretor|emp|corresp|valor|renda|financ".

### Atualização da base de ativos (07/12/2026, pedido do usuário)
- BaseAtivos lida via get_spreadsheet (A nome, D atividade, M status, O nascimento, AJ GR, AL GV) → 55 linhas: 6 GVs + 49 corretores. Saíram Paulo Henrique Campos Almeida e Flávio Henrique Peres Whiteman (Flávio foi para FORA_BASE da roleta, porque aparece em folhas antigas); entrou Sara Sabino Ligeiro (GV Bruno / GR Patricia). GVs Ivan e Sandro não estão mais na base. Márcia Regina continua GV Bruno.

### Pastas — calendário e Análise das ACs (07/12/2026, pedido do usuário)
- pastas/index.html: os botões de mês viraram um calendário compacto no topo (direita), no estilo do de visitas, com o nº de ACs por dia; toque num dia = só aquele dia; "+ Somar dias" junta dias; nome do mês ou "mês inteiro" = mês todo (padrão: mês atual); "todos" = tudo. Endereço: #AAAA-MM, #todos ou #d1,d2.
- O quadro "Mês a mês" saiu da página e foi para pastas/analise.html (botão "📊 Análise das ACs", senha = a mesma das outras análises, sessionStorage analise_ok), junto com rankings por equipe, correspondente, empreendimento e corretor (filtro por mês).
- **Viraram venda (07/12):** coluna no Mês a mês da Análise das ACs = pastas do mês cujo FID (Pastas C) aparece na aba Vendas (Q FID; mês da venda = AK). Ler Vendas!Q1:Q400 e AK1:AK400 (com B) → /tmp/pas/vendas_fid.txt ("FID sem ponto|AAAA-MM", sem os 3799) antes de rodar pastas_atualizar.py; sem o arquivo o script mantém as vendas já publicadas. Vendas sem FID na planilha não entram.
- **Rankings da Análise das ACs (07/12):** por GR, GV, corretor, empreendimento e correspondente, com as mesmas colunas do Mês a mês (sem rascunho), ordenados por vendas. GR = pelo GV da pasta (Aldinei/Pina/Ícaro → Take; Mada/Bruno/Sandro → Paty; Débora/Ivan → Guga); GV que não existe mais → GR atual do corretor (EQUIPE/FORA_BASE de roleta/dados.js); senão "Sem GR (equipe inativa)".
- **Vendas comercial × facilitada (07/12):** Mês a mês tem "Vendas comercial" (pastas → venda pelo FID; base das conversões e dos rankings) e "Vendas facilitada" (aba Vendas com G "Venda facilitada" = verdadeiro e SEM FID na Q, pelo mês da Data Confirmação Venda 2.0 = coluna F; sem F usa o mês da venda AK; não passam por pasta — regra do usuário 07/12 12:29). Ler Vendas B, F:H, Q, AK, AM → /tmp/pas/vendas_fid.txt e /tmp/pas/vendas_fac.txt ("AAAA-MM|n") antes de pastas_atualizar.py. Nunca ler a coluna M (nome do cliente).
- **Vendas facilitada nos rankings (07/12):** /tmp/pas/fac_lista.json = [[AAAA-MM, Imobiliária (Vendas S), Corretor (Vendas T), Empreendimento (Vendas D)]] das vendas facilitadas sem FID; pastas_atualizar.py publica em PASTAS.fac e cada ranking ganha a coluna "Vendas facilitada" (GR pelo GV da imobiliária; correspondente = "Venda facilitada (sem pasta)"). NUNCA ler Vendas M nem Z (nomes de clientes). Nome duplicado ("Layane ... Bispo Silva Santos Bispo") é corrigido pelo script.
- **(07/12 12:33)** Ranking por GV: só os 6 GVs ativos (Aldinei, Bruno, Débora, Madeleine, Pina, Ícaro); o resto vira "Sem GV (equipe inativa)". Ranking por corretor: só corretores ativos (EQUIPE de roleta/dados.js); o Total desse ranking soma só os ativos.
- **(07/12 14:46)** Página Pastas: sem a coluna Corretor (nem na busca); nova coluna FGTS = Pastas N "FGTS apurado" (13º campo do dados.js). A chamada de Pastas agora tem 5 ranges: ["Pastas!A1:C1000","Pastas!E1:H1000","Pastas!Q1:Q1000","Pastas!J1:L1000","Pastas!N1:N1000"].
- **(08/12 10:14)** Página Pastas: cards "Vendas comercial" (pastas do período com FID na aba Vendas) e "Vendas facilitada" (PASTAS.fac do período; 5º campo = data AAAA-MM-DD da Confirmação 2.0 ou da venda, para o filtro por dia). fac_lista.json agora tem 5 campos: [mês, Imobiliária S, Corretor T, Empreendimento D, data].
- **(08/12 12:14)** Pastas: AC que virou venda fica marcada na lista (barra e selo "venda comercial" laranja ou "venda facilitada" lilás). /tmp/pas/vendas_fid.txt agora tem 3 campos "FID|AAAA-MM|C ou F" (F = Vendas G "Venda facilitada" verdadeiro); 14º campo do dados.js = tipo. As facilitadas com AC contam no card Vendas facilitada (pela data da pasta) e saem do card Vendas comercial.
- **(08/12 12:26) Tipo da venda ligada à AC:** se Vendas H "Venda Comercial?" = verdadeiro → comercial, mesmo que G "Venda facilitada" também esteja verdadeiro (caso da AC-00644966 / OP-006890774). Facilitada só quando G = verdadeiro e H ≠ verdadeiro. Hoje todas as 72 vendas com FID ficam comerciais.
- **(08/12 12:31) REGRA DA VENDA COMERCIAL (definida pelo usuário):** aba Vendas com N Status = "Ativado" E O Fase = "Fechado e ganho" E P Data de ativação preenchida → venda comercial, no mês da Data de ativação. Ligação com a AC pelo FID (Q). Distratadas (3 hoje) e "Rascunho/Proposta Aprovada" não são comerciais. /tmp/pas/vendas_fid.txt = "FID|AAAA-MM da ativação|C" só com essas. Ler Vendas B e N:Q (NUNCA M, nome do cliente). Facilitada continua: G verdadeiro, sem FID, mês da Confirmação 2.0 (ou da venda).
- **(08/12 12:46) Contador de Vendas com a regra nova:** /tmp/a/vendas.txt agora é montado da aba Vendas (B, C:H, Q, S:T, AK, N:P — nunca M/Z), com a seção extra "## ST" ("OP Status;Fase;Data de ativação;G"). vendas_atualizar.py: Comercial = Ativado + Fechado e ganho + ativação (mês da ativação); Facilitada = G verdadeiro sem FID (mês da confirmação 2.0, senão da venda); distratadas e o resto não contam. Facilitadas Migradas seguem como antes.
- **Rotina (08/12):** vendas = UMA leitura get_spreadsheet ranges ["Vendas!B1:H120","Vendas!N1:Q120","Vendas!S1:T120","Vendas!AK1:AK120"] → `python3 tools/vendas_montar.py ARQ` (gera todos os arquivos de vendas) → vendas_atualizar.py e pastas_atualizar.py. OPs/PAS da semana: `python3 tools/semana_recontar.py ARQ_OPS AAAA-MM-DD /tmp/pas/pastas.txt`.

- **Contador de vendas, padrão único (pedido do usuário 09/12):** todos os meses com o mesmo layout de novembro: banner à esquerda no tamanho do de novembro (720x964; sem banner = espaço reservado do mesmo tamanho com o nome do mês), prédio no meio com tamanho fixo e maior (coluna de 290px; caixa de 6 andares, mesma escala) e placar 2x2 com Total, Comercial, Facilitada e Facilitada Migrada (sempre visíveis, mesmo com 0).
- **Roleta, GR Bruna (pedido do usuário 09/12):** os GRs Takeashi e Gustavo saíram; a GR Bruna assumiu as duas equipes. As planilhas não mudaram; na roleta (dados.js) Takeashi e Gustavo são apresentados como Bruna, histórico incluído. Folhas novas: gr "Bruna" ou "Patricia". Cache dados.js?v=42.
- **Contador de acessos (pedido do usuário 09/12):** GoatCounter, painel https://direcionalvendascps.goatcounter.com/ (conta do usuário). Toda página .html tem, antes de </body>: <script data-goatcounter="https://direcionalvendascps.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>. Página nova = colocar a mesma linha. Anônimo (não identifica a pessoa); acessos de localhost não contam.

### Corujão de 10/12/2026 (quinta, p/ 12/12)
- 03/12 arquivado em corujao/2026-12-03.html; corujao/ = 10/12, `ate` 13/12 (domingo), 36 promessas = 82 agendamentos (19:10: item 30 virou Robson 1 no lugar de Roberto; + Eleno 2, Mauro 1; 17:43: 15:53: + Marcelo 1, Fer 3 (Fernanda), Jorge 3, Fábio 3, Sara 2, Maria Guilhermina 2) (José Raimundo 1 às 12:07; Lúcia 2 (= Vanderlucia), Fabiana 2, Larissa 2, Vanessa 3 às 14:11) (Custódio 4 entrou às 10:55; Antonio 2, Jonathan 2, Ana Luiza 3 às 11:05; Flavia 3, Paulo 2, João Gabriel 2, Ana Lu 1 às 12:03 — essa lista veio sem Custódio/Antonio/Jonathan/Ana Luiza, mantidos).
- Primeiro corujão com GR Bruna (Takeashi e Gustavo saíram): equipe do corujão = EQUIPE ativa da roleta (49), GRs Bruna (15 prometidos) e Patricia (20). corujao_atualizar.py ordena os GRs dinamicamente (Bruna, Patricia, e os antigos se aparecerem).
- Promessas: Cláudio 5, Ronaldo 1, Lincoln 3, Guilherme 3, Clarice 3, Amekion 3, Aloisio 3, Isabella 2, Luciana 2 (Lemes), Valda 2, Luís Fernando 2, Paola 1, Teca 2, Sônia Maruki 3, Custódio 4, Antonio 2 (Duarte Lobo Neto), Jonathan 2 (Pereira da Silva), Ana Luiza 3 (Martins).
- Análise: `python3 tools/corujao_analise.py "DD/MM/AAAA HH:MM" --dias 2026-12-10 --ate 2026-12-13 --rotulo "Corujão 10/12 p/ 12-13/12" < /tmp/cja/linhas.txt` (linhas "E|H|J" dos criados em 10/12) em toda rodada até 14/12 (link analise.html?c=2026-12-10).
- Atualizar com `tools/corujao_atualizar.py` (Agendamentos A,E,J criados em 10/12) em cada atualização do dia e mandar os prints (`tools/prints_corujao.py`).

## Checagem de corretores ativos — 1ª atualização do dia (pedido de 10/12/2026, SEMPRE)
- Na 1ª rodada do dia (02:05): ler BaseAtivos!A2:A200 e D2:D200 (nome e Atividade; GVs = "Gerente de Vendas") e, só para quem entrou, M, O, AJ, AL da linha. Comparar com a EQUIPE de roleta/dados.js.
- Quem saiu: tirar de /tmp/a/base_ativos.txt e rodar `base_atualizar.py /tmp/a/gvs_ativos.txt < /tmp/a/base_ativos.txt` + `aniv_filtrar.py /tmp/a/ativos.txt`; tirar da EQUIPE da roleta (subir o ?v= do dados.js) e de DADOS.equipe do corujão; rodar visitas_atualizar, corretores_atualizar, conv_atualizar (a equipe dessas páginas vem do agendamentos).
- Quem entrou: linha em base_ativos.txt, tools/gv.json (GV pela coluna AL), EQUIPE da roleta e equipe do corujão.
- Vendas: nome de quem não está na EQUIPE ativa aparece como "Ex-corretor(a)" (a venda continua contando) — vendas/index.html carrega ../roleta/dados.js.
- Conferir com Playwright o texto das páginas (agendamentos, visitas, corretores, conversao, vendas de cada mês, roleta, corujao) procurando nomes que não estão na base.
- 10/12/2026 14:30: saíram Ellen Cassia, Franciely Gomes, João Eduardo de Moraes e Lucas Vinícius; entrou Maria Guilhermina dos Santos (GV Débora, GR Gustavo → Bruna na roleta/corujão). Base: 46 corretores + 6 GVs.
- 12/12/2026 02:05: saíram Larissa Gabriele Vitor (GV Débora) e Márcia Regina Masini Visibelli (GV Bruno). Base: 44 corretores + 6 GVs. Ficaram só nos registros históricos (visitas já feitas e corujão de 10/12, onde a Larissa tinha prometido 2).

## Competição dos GVs — regra de pontos (pedido de 10/12/2026, simplificada às 14:43; desde 14:45 SÓ GVs, sem GR; prêmio R$ 100,00 desde 14:50; vale a partir do corujão de 10/12)
- Cada corretor: agendou (≥1 válido) = 1 ponto; bateu o compromisso (válidos ≥ prometido) = + o número prometido. Nota da equipe = pontos ÷ corretores ativos (2 casas). Empate: total de agendamentos.
- corujao_atualizar.py grava em competicao.js o `prom` (nome completo → prometido) a partir de DADOS.corretores + equipe.lista.
- Desde 10/12 16:03: a Competição dos GVs (competicao.js) é atualizada junto com o placar (corujao_atualizar.py) e o print `corujao-6-competicao-gvs.png` vai SEMPRE junto com os prints do corujão.
- **Escala de domingo dos GRs (10/12/2026):** a partir de 13/12 alterna Paty → Bruna (13/12 Paty, 20/12 Bruna, 27/12 Paty...). Até 06/12 vale o rodízio antigo Paty → Take → Guga. Está em calendario/index.html (grDomingo) e roleta/index.html.
- 10/12/2026: Marcio Takeashi e Gustavo Moura saíram dos aniversários do calendário (não são mais GRs do time).

## Reconstrução do /tmp (11/12/2026 18:05: o ambiente foi trocado e o /tmp sumiu)
- `python3 tools/reconstruir_tmp.py` recria /tmp/a/semanas.txt (das semanas de corretores/index.html) e /tmp/a/calc.txt (da tendência de gestao/index.html).
- /tmp/a/mes.txt: "Realizado Semanal" + linhas "EQUIPE GV GR valores..." (de 'Dezembro/26'!C26:AY35) + "Meta GRs".
- /tmp/a/ag_final.txt e /tmp/a/real_final.txt: ler Agendamentos!E2:E3000, H2:H3000, J2:J3000 e Visitas!I2:K1500 (nunca C); ag_final = "AAAA-MM-DD NOME 1" por data da visita (E), real_final = Visitas K + I; manter só datas >= 2026-10-01 (início da página de visitas).
- Corujão: /tmp/cj10.txt e /tmp/cja/linhas.txt saem direto da aba Agendamentos (linhas com A = data do corujão; E, H, J).
- Hook .git/hooks/pre-commit (versao.json) e fontes em /tmp/fonts precisam ser recriados.

## GR Bruna no site todo (pedido de 11/12/2026 18:14)
- A partir de 08/12/2026 não aparece mais GR Takeashi nem GR Gustavo: todos os GVs e corretores deles são da GR Bruna (Aldinei, Ícaro, Pina e Débora). A planilha ainda traz Takeashi/Gustavo: os scripts trocam (base_atualizar, gestao_atualizar a partir de dez/2026, vendas_atualizar a partir de dez/2026, corujao_analise a partir de 08/12).
- Equipes das páginas (agendamentos, visitas, corretores, conversão, pastas/análise) = Bruna e Patricia. Histórico antes de 08/12 (meses anteriores da gestão, ativações de meses anteriores, corujões antigos) continua com os GRs da época.
- Calendário: Ativo Dalben de Take/Guga a partir de 08/12 virou Bruna. Aniversário da GR Bruna Mello = 16/12.

## GV novo João Guilherme (13/12/2026 02:05)
- Apareceu na BaseAtivos o GV João Guilherme de Oliveira Alves (Reativado, GR Patricia, conta "EQUIPE JOÃO GUILHERME") com 5 corretores: Amanda Tais Lima Sabino, Bianca Camargo, Carlos Renato Chagas Dias, José Gustavo de Campos da Silva, Thais Cristina de Oliveira Lima. Entraram nas equipes (agendamentos/roleta), em tools/gv.json e nos aniversários (só dia/mês). Não entram no corujão de 10/12 (histórico). Na 'Dezembro/26' ainda não há linha dele (só "---" na Patricia).
- Semana 13/12 aberta no /tmp/a/semanas.txt e no calc.

- Roleta: ao publicar folhas, atualizar também `const ATUALIZADO` na linha 3 de roleta/dados.js (data/hora da publicação).

- Nome curto: "Maria Guilhermina dos Santos" aparece como "Maria Guilhermina" (CURTO_FIXO nas páginas da roleta). Na folha da roleta, "Maria"/"Maria G." da GV Débora = Maria Guilhermina.
- Nome curto: "Mauro de Pinho Micaela" aparece como "Mauro de Pinho" (CURTO_FIXO).

## Vendas: meses fechados congelados (pedido de 14/12/2026 12:02)
- O usuário liberou a atualização de dezembro. Regra: meses anteriores ao mês vigente ficam como estavam publicados (vendas e Facilitadas Migradas, para não perder o histórico); o mês vigente vem inteiro da planilha, INCLUSIVE as Facilitadas Migradas que a planilha passou para ele (as 11 de novembro aparecem em novembro e também em dezembro). Implementado em tools/vendas_atualizar.py. NÃO fazer mais `git checkout vendas/index.html`.
- 14/12 12:58: Facilitadas Migradas NÃO contam para a meta, nem para o "Faltam"/"Meta batida", nem acendem o prédio. Só aparecem no card "Facilitada Migrada" e no TOTAL. Se uma migrada virar Comercial (Ativado + Fechado e ganho) no mês vigente, conta como Comercial e sai das migradas (vendas_atualizar.py).
- 14/12 13:01: Equipe/GV "Shirley" = Pina (mesma pessoa): padronizado para "Pina" (pastas_atualizar, vendas_atualizar, pastas/analise).

## Só corretores ATIVOS no site (15/12/2026)
- Pedido do usuário: "limpar a base do site dos corretores inativos, deixar apenas corretores ATIVOS". Escolha dele: tirar o NOME e MANTER os números.
- `tools/anonimizar.py` troca o nome de cada inativo por um rótulo próprio "Ex-corretor N" (mapa estável em `tools/ex_corretores.json`) em todas as páginas de dados (menos gestao/index.html e calendario). Totais e contagens não mudam.
- Roda sozinho dentro do `carimbo.py` (toda atualização). Inativos novos são descobertos sozinhos (pastas, vendas, dias, roleta) comparando com `tools/ativos.txt`.
- Na checagem diária das 02:05: reescrever `tools/ativos.txt` com a coluna A da BaseAtivos (um nome por linha).
- Apelidos de inativos nas promessas do corujão: dicionário APELIDOS no script.

### Corujão de 17/12/2026 (quinta, p/ 19/12)
- 10/12 arquivado em corujao/2026-12-10.html; corujao/ = 17/12, `ate` 20/12 (domingo). Promessas às 11:28: Fábio 4, Clarice 5, Guilherme 5, Cláudio 5, Aloísio 5, Paulo 3 (= 27); 12:14: + Sara 3, Sônia 5, João Gabriel 2, Custódio 2 (= 39); 13:38: Custódio 4, + Isabella 2, Rose 2 (Roseli Martim, Ícaro), Paola 1, Roberto 1, Luís Fernando 2, Teca 1, Roseli 2 (Roseli Sampaio, Débora) (= 52); 14:19: + Ana Luiza 2, Jorge 3 (= 57); 14:49: + Marcelo 1, Ronaldo 1, Robson 1 (= 60); 15:41: + Antonio 2 (= 62); 16:24: + Jonathan 3 (= 65); 17:01: + Maria Guilhermina 1, Layane 3 (= 69); 18:15: Teca 2, + Lúcia 2 (Vanderlucia) (= 72). Luiz Claudio Pissini entrou na equipe do corujão (Pina).
- Rodada: montar /tmp/cj17.txt ("17/12/2026 DD/MM/AAAA NOME" dos criados em 17/12) e /tmp/cja/linhas17.txt ("E|T/F|J"), depois `bash tools/run_cj.sh "DD/MM/AAAA HH:MM"` (corujao_atualizar + análise 17/12 + agend_hoje + carimbo + prints em /tmp/pc + commit). Mandar os prints do corujão a cada atualização do dia.
- **Sorteio do último corujão do ano (pedido de 17/12 12:15):** página própria corujao/sorteio.html (pedido 12:43: "numa página à parte, como a competição dos GVs"; botão "🎁 Competição Corretores" (nome pedido às 12:47) na barrinha do placar, só aparece com DADOS.dia = 2026-12-17; sem senha; arte em corujao/sorteio-2026-12-17.png; dados em corujao/sorteio.js gerado por tools/sorteio_atualizar.py dentro do run_cj.sh). Regras: ≥2 agendamentos criados em 17/12 (válidos até 20/12) + bater a promessa + conversão > 50% das visitas agendadas para sábado 19/12 (coluna H, via corujao/analise.js). Prêmios: PIX R$100 e R$50, panetone, polo. Apuração 21/12 — manter run_cj.sh rodando até 21/12 para a coluna H entrar. Print: corujao-7-sorteio.png.

## Páginas de análise: SEMPRE com seleção de dias (pedido de 17/12/2026 12:46)
- "quando criar a página de análise, sempre deixar a possibilidade de selecionar os dias que queira fazer a análise também" — manter o layout atual e acrescentar o seletor.
- corujao/analise.html: barra "Dias da visita" (Todos + um botão por dia; dá para marcar vários) acima dos números; os cards "Por dia da visita" também são clicáveis. KPIs, conversão e tabelas por GR/GV/corretor usam só os dias escolhidos. A escolha fica no endereço (&d=AAAA-MM-DD,AAAA-MM-DD), dá para mandar o link já filtrado.
- Toda página de análise nova deve nascer com esse seletor de dias.

### Desafio dos GVs — último corujão do ano (17/12/2026, pedido de 13:16)
- Só no corujão de 17/12 (COMP.dia = 2026-12-17) corujao/competicao.html troca a regra de pontos pelo "Desafio dos GVs" (arte em corujao/desafio-gvs-2026-12-17.png, toque amplia). Os outros corujões continuam com a regra de pontos.
- Regras por GV: (1) mínimo 6 agendamentos da equipe (corretores ativos, criados em 17/12 com visita até 20/12); (2) agendamentos da equipe ≥ soma das promessas dos corretores da equipe (equipe sem promessa não cumpre); (3) conversão ≥ 50% nas visitas marcadas para sábado 19/12 (coluna H, via analise.js).
- Prêmios: R$ 100,00 para a melhor conversão de sábado entre os que cumprem as 3 regras (desempate: mais visitas, mais agendamentos); R$ 50,00 sorteado entre os que cumprem. Apuração 21/12.

- 17/12/2026 13:25: corujao/competicao.html ficou SEM senha (pedido do usuário). A análise do corujão e a análise de presença continuam com senha.

## Ex-corretor NÃO aparece no site (pedido de 17/12/2026 18:13)
- Os números dos inativos continuam somando nos totais (decisão de 15/12), mas nenhum "Ex-corretor N" aparece na tela.
- `esconde-ex.js` (raiz) está em TODAS as páginas (`<script src="../esconde-ex.js?v=2">` antes do </body>): esconde a linha/cartão/etiqueta/opção com "Ex-corretor N" e, nos gráficos .hbar, o rótulo e a barra. Página nova: incluir esse script.
- Corujão (index e arquivados): extras e gráfico já filtram "Ex-corretor" no JS.
- Corretor que agenda e não está na base ativa (ex.: Maria Cecilia Pina Goda em 17/12) vira "Ex-corretor N" pelo anonimizar e some da tela; o agendamento conta no total.

## 18/12 02:10 — ativos e Ex-corretor(a) em vendas
- Checagem diária: saiu Mariana Lazaretti Salomão (inativa); entrou Maria Cecilia Pina Goda (GV Pina / GR Bruna, aniversário 16/06) — tirada/incluída em roleta EQUIPE, gv.json, corujao/index.html, agendamentos/visitas/conversao/corretores e calendário.
- vendas/index.html: o próprio JS rotula inativos como "Ex-corretor(a)"; agora essas linhas saem dos rankings "Quem já vendeu" e "Migradas" (filter), os totais continuam iguais.
- tools/cj_ler.py aceita o dia como 2º argumento (`python3 tools/cj_ler.py ARQ 18/12/2026` → /tmp/cj18.txt, /tmp/agh18.txt). Rodar com o dia de hoje para os agendamentos criados hoje e sem argumento para o corujão de 17/12.
- (18/12 10:40) anonimizar.py agora DEVOLVE o nome de quem estava no mapa de ex-corretores e voltou para tools/ativos.txt (Maria Cecilia Pina Goda era "Ex-corretor 75" e tinha sumido das listas). Roleta 18/12 manhã (Bruna) publicada, cache v=59; "Lucas" e "Juliana" (Aldinei) ficaram de fora (não estão na base).
- (18/12 14:47, pedido do usuário) Regra 2 mudou: Desafio dos GVs — GV com 6+ agendamentos cumpre a regra 2 mesmo sem bater a meta de promessas; Competição dos Corretores — corretor com 2+ agendamentos cumpre a regra "bater a promessa" mesmo sem bater (competicao.html desafio() r2 e sorteio.html r2).
- (19/12 02:05) Entraram na BaseAtivos Juliana Gomez (aniv 01/12) e Lucas Lacerda Pereira de Brito (aniv 15/06), ambos GV Aldinei / GR Bruna — são o "Lucas" e a "Juliana" das folhas da roleta (incluídos na manhã de 18/12 da Bruna como fora do squad). tools/dz_parse.py: aplica linhas de 'Dezembro/26' (JSON {"values":[...]}) em /tmp/dez_raw.txt e /tmp/a/mes.txt já com os overrides de VN.
- **(19/12 19:51) REGRA NOVA DA VENDA COMERCIAL (usuário):** além de Ativado + Fechado e ganho, conta como COMERCIAL (em todas as análises) a venda com coluna H "Venda Comercial?" = verdadeiro E FID (Q) preenchido, mesmo sem ativação (ex.: OP-007314544 "Enviado para aprovação/Contrato comunicado"). Mês = Confirmação 2.0 (F), senão mês da venda (AK). Distratadas não contam. Implementado em vendas_montar.py (5º campo "H" na seção ## ST e vendas_fid.txt) e vendas_atualizar.py. Dezembro foi de 7 para 11 (6 comerciais + 5 facilitadas).
- **Virada de semana (feita em 20/12 02:05, repetir a cada domingo):** em /tmp/a/semanas.txt criar "## AG AAAA-MM-DD" e "## VIS AAAA-MM-DD" (vazios, logo depois dos blocos da semana anterior); no /tmp/a/calc.txt acrescentar "DD/MM 0 0 0 0 0 "; `semana_recontar.py ARQ_OPS AAAA-MM-DD(novo domingo) /tmp/pas/pastas.txt` (reconta a nova e a anterior; pôr os números nas duas linhas do calc); nova coluna em 'Dezembro/26' (20/12 = H). tools/cj_ler.py agora grava no bloco AG da semana do dia (domingo) automaticamente; criar /tmp/aghDD.txt e trocar em tools/run_cj.sh.
- (21/12 06:08) Na aba Vendas a coluna N ("Status") ficou SEM título e vazia em todas as linhas → vendas_montar.py para no assert. Vendas NÃO atualizadas (site mantém o de 20/12: dez = 11 + 18 migradas) até o usuário dizer o que mudou. Não ler outras colunas (M e Z proibidas) para achar o Status.
- (21/12 10:27, usuário) Competição dos Corretores: regra 3 passa a ser conversão de sábado de 50% OU MAIS (antes >50%) — corujao/sorteio.html.
- (21/12 10:39, usuário) Tabela da Competição dos Corretores ordenada pela % de conversão de sábado (maior → menor; sem visita de sábado no fim).
- (21/12 11:12, usuário) Calendário do corujão: mostrar PROMESSA/REALIZADO; bateu = tudo verde, não bateu = realizado em vermelho (classes cal-ok/cal-nok em todas as páginas corujao/*.html).
- (21/12 11:36) corujao/resultado-gvs.html = arte 1080x1350 do resultado do Desafio dos GVs (sem ganhador, escolha do usuário). Print: python3 /tmp/print_res.py ARQ SAIDA.png (screenshot do #arte com fontes locais).
- (21/12 12:10) corujao/resultado-corretores.html = arte do resultado da Competição (Guilherme e Jonathan classificados; quase lá). corujao/roleta-premios.html = roleta ao vivo: onde parar leva PIX R$100, o outro R$50 (crypto.getRandomValues, nada pré-definido). NÃO girar pelo usuário; ele gira ao vivo. Links em sorteio.html.
- (21/12 12:10) corujao/roleta-teste.html = cópia de teste da roleta dos PIX (faixa vermelha, não vale).
- (21/12 12:20) roleta-teste.html excluída. roleta-premios.html agora tem senha (mesmo hash/sessionStorage 'analise_ok' da Análise do Corujão).
- (21/12 14:05) Roleta dos PIX girada pelo usuário em 21/12 13:55: Jonathan R$100, Guilherme R$50. Arte: corujao/resultado-roleta.html (link em sorteio.html).
- (21/12 14:05) vendas_atualizar: Facilitada = G verdadeira e não comercial MESMO COM FID (antes exigia sem FID; OP do Aloísio ganhou FID e sumia). Dez passou a 12 (6 com + 6 fac: entrou também Ana Lucia OP-007261367, G + FID + Rascunho).
- (21/12 16:29) Usuário: 'voltar o resultado antigo' → apuração do corujão 17/12 CONGELADA no estado de 21/12 10:06 (sábado 9 de 47; Competição: só Guilherme e Jonathan; GVs sem ganhador). tools/congelado/linhas17.txt e cj17.txt; cj_ler.py sem dia (17/12) só copia o congelado e não lê nada. Mudanças posteriores (Teca linha 54 data 18→19/12; Aloísio linha 78 realizada) NÃO entram no corujão.
- (21/12 17:30) GESTÃO revisada a pedido do usuário ("verifique todos os itens, de OPs a Vendas"):
  * VN: a aba 'Dezembro/26' não tem VN preenchido → vendas_atualizar.py grava tools/vn_semanas.json (dia de cada venda: ativação > Confirmação 2.0 (T) > 1ª vez vista, guardada em tools/vn_datas.json) e gestao_atualizar.py usa isso no VN semanal por GV e na tendência do mês atual. Dez = 12 (Mada 7, Bruno 2, Aldinei 1, Ícaro 1, Pina 1); semanas 06/12=2, 13/12=9, 20/12=1.
  * Tendência (últimas 6 semanas): semanas do mês atual = mesmos totais do "semana a semana" (aba do mês). calc corrigido: 15/11 OPs 651 (era 91), 22/11 OPs 664 e VIS 51 (era 0 e 50), 29/11 = 566 140 37 8 7 (aba; antes 570 178 44). O recontar de OPs (OPs2°Sem A2:A900) corta semanas antigas — só serve para 13/12 e 20/12.
- (22/12 10:28) Respostas do usuário:
  * "excluir qualquer vínculo de Shirley Pina e seguir os corretores conforme a planilha aba de ativo": tools/ativos.txt = BaseAtivos (47; saíram Maria Cecilia Pina Goda, Robson de Oliveira, Sirlene Aparecida da Silva, Shirley). tools/gv.json refeito pela coluna AL (equipe) — ex-Pina: Eleno e Paola → Aldinei; José Luis e Vanessa → Ícaro; Luiz Claudio, Mauro e Ronaldo → Débora. Shirley em SAIRAM (base_atualizar.py; sem aniversário). Gestão: GV Pina fora das metas/realizado de dez (a linha "Pina" da aba 'Dezembro/26' é ignorada). Vendas e pastas de dez da equipe Pina vão para o GV atual do corretor (gv.json); sem GV ativo = "Sem equipe ativa". roleta/dados.js EQUIPE refeita (42). Meses fechados (nov e antes) e páginas antigas do corujão ficaram como estavam.
  * Venda "Reprovado" CONTA (status administrativo, não interfere na venda). Só Distratado exclui.
  * Migrada do Cláudio (OP-006814184) conta em dez — já entrou como comercial (Ativado em 22/12).
- (22/12 10:34) Usuário: 'se está ativada, ela conta como comercial' → Comercial = Status Ativado (com data de ativação), sem exigir a fase Fechado e ganho; inclusive migrada que foi ativada.
- (22/12 10:42) Usuário: hoje (terça 22/12) NÃO há roleta (festa de confraternização). Não cobrar folhas de 22/12.
- (23/12 09:40) Roleta 23/12 manhã publicada. 'Marcos' (Ícaro, CRECI 236127) não está na base → não lançado, perguntado. Fabiana (Mada, CRECI 326901) riscada na folha da Paty → não lançada, perguntado.
- (23/12 12:15) roleta EQUIPE: GR segue o GV (Mada/Bruno = Patricia; Aldinei/Ícaro/Débora = Bruna). Layane (Mada) estava em GR Bruna por causa do nome duplicado na base — corrigido.
- (23/12 14:00) Roleta 23/12 tarde publicada (Bruna e Patricia). Fabiana entrou na TARDE da Paty (na manhã estava riscada). Lúcia = Vanderlucia; José Raimundo (Ícaro). Marcos (Ícaro, CRECI 236127) segue fora (não está na base).

- 24/12 02:05: José Luis Gomes de Araujo (Ícaro) saiu da BaseAtivos (46). Tirado de tools/ativos.txt, tools/gv.json, base_ativos e EQUIPE da roleta (dados.js?v=69).

- 26/12 10:05: semana_recontar passou a dar 623 para 13/12 (a aba OPs2°Sem tem limite de 900 linhas e as OPs antigas saem). MANTER 13/12 = 632 no calc; só atualizar a linha 20/12 (e, depois da virada, só a semana nova).

- **Virada 27/12 (feita na 02:05 de 27/12):** blocos ## AG/## VIS 2026-12-27 criados em /tmp/a/semanas.txt (OPS/PAS 2026-12-27 criados pelo semana_recontar), linha "27/12 0 0 0 0 0" no calc, run_cj.sh com agh27. Semana 27/12 = coluna I da aba 'Dezembro/26' (cabeçalho C24:AY24: E=29/11, F=06/12, G=13/12, H=20/12, I=27/12, J=03/01). semana_recontar agora SÓ com 2026-12-27 (reconta 27/12 e 20/12); 20/12 fechou em 306; 13/12 fixa em 632.
- 29/12 02:05: entraram na BaseAtivos (48) Ana Arlete de Jesus Abreu (GV Aldinei, GR Bruna, aniv 23/01) = a "Arlete"/"Anna Abreu" das folhas da roleta; e Marcos William da Paz (GV Ícaro, GR Bruna, aniv 19/11) = o "Marcos" do Ícaro. Incluídos em ativos, gv.json, base_ativos e EQUIPE da roleta (dados.js?v=74).
- (29/12 09:45) Usuário confirmou: "Arlete" = Ana Arlete de Jesus Abreu (lançada fora do squad na integral de 19/12 da Bruna) e "Marcos" = Marcos William da Paz (lançado no squad da manhã de 23/12 da Bruna). dados.js?v=76.
- 01/01/2027 02:05: VIRADA DE ANO — a planilha zerou Agendamentos (só 8 linhas), Pastas (só cabeçalho), Vendas (só cabeçalho, "Mês da Venda" 01/12/3799) e Visitas (vazia); na 'Dezembro/26' as colunas derivadas (AG/VIS/PAS/VN) também zeraram (ex.: Ícaro AG 0). OPs2°Sem e BaseAtivos seguem intactas; não existe aba 'Janeiro/27'. DECISÃO: site CONGELADO com os dados de 31/12 22:05 para agendamentos/visitas/pastas/vendas/mês; só OPs da semana 27/12 atualizadas (230). NÃO rodar cj_ler, pastas_ler/atualizar, vendas_montar/atualizar, dz_parse nem visitas novas até o usuário orientar ou a planilha voltar.
