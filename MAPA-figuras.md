# MAPA-figuras: vocabulário de figuras e composição do TCC v11 (levantamento, só leitura)
Fonte: visual-v11/tcc-lumina-v11-a4.pdf (38 pág.) e .html; geradores v8_f*.py, v6_m*.py, motor_v8.py (V = pasta visual-v11).
f.N = folio impresso (PDF = N+1; ref/v11-todas/pNN.png usa o índice do PDF). A5: ref/v10-a5-mosaico.png (62 pág.). Pág. 19-34 vieram de arq/*/folha.html e v6_mR*.py.
Cada ficha: nome | folhas | pergunta | dado | como (arquivo:linha) | NÃO usa.

## Dados (f.1 a 17, 35, 36)
1 Faixa de números | todas as folhas de dado | quanto? | 3 a 4 totais, o 1º é o herói | HTML grid, tcc-lumina-v11-a4.html:21-28; motor_v8.py:272 | sem borda, cartão ou ícone; unidade e conector (R$, mil, a, de) a 46% do algarismo (motor_v8.py:263)
2 Waffle (um quadrado por unidade) | f.5 (189 em 3 linhas de 63: 12/50/127), f.10 (30: 20/8/2) | que parte do todo? | contagem discreta N com 2 a 3 classes | SVG, v8_f05.py:18-37, v8_f10.py:48 | sem borda; cheio e claro; só a classe que importa em azul
3 Barras horizontais ordenadas, 1 destaque | f.1 (9 áreas), f.17 (8 sistemas, Lumina em azul, resto cinza) | quem é maior? | ranking de uma medida | SVG, motor_v6_base.py:197 barras_destaque; v8_f17.py | sem caixa, sem eixo, sem grade; um fio vertical só
4 Barra em 3 estados + colunas | f.9 (9 plataformas: inteiro/parte/não) | quantas de 35 cada uma mostra? | parte de todo por item | SVG, v8_f09.py:19 | sem número dentro da barra; contagens em colunas à direita; sem caixa
5 Barra cheia x vazada, faixa e ponto | f.12, f.15, f.35 | quanto, com que incerteza? | valor medido x faixa estimada | SVG, motor_v8.py:172-183; v8_f12.py:30, v8_f15.py:38, v8_f32.py:109 | sem sombra; ESTIMATIVA = só contorno
6 Barras de faixa mín-máx com logos | f.3 (mensalidade) | quanto custa por conjunto? | min e max por grupo | SVG, v6_m1a.py:221-293 | sem tabela; logo inline, não cartão
7 Colunas por semana (múltiplos de escala própria) | f.12 (17/08 a 28/11), f.14 (3 séries + numeral à direita) | e ao longo do tempo? | série temporal | SVG, v8_f14.py:74 | sem legenda de caixa; nome da série acima, escala própria
8 Linha com rótulo direto | f.13 (35,6% a 4,6%) | subiu ou caiu? | 4 pontos | SVG, v8_f13.py:58 | sem grade, sem legenda; ponto final maior
9 Régua de prazo com faixas | f.4, f.15 | em quanto tempo? | intervalos P10-P90 e ponto | SVG, v8_f04.py:47 (visto só no mosaico) | sem caixa; escala única para todos
10 Trilho de estações | f.6, f.7 (rotinas 1 a 12) | em que ordem acontece? | sequência de 4 a 6 passos | SVG, v8_f06.py:38,67 | sem caixa; só 1 disco cheio por trilho (o passo que o sistema decide)
11 Cadeia em 3 colunas (tabela de fios) | f.5 (regra, código, teste) | o que liga a quê? | causa a efeito em 3 passos | SVG, v8_f05.py:62 | sem caixa; seta e fio entre linhas
12 Duas linhas do tempo na mesma régua | f.11 (fábrica x Lumina) | quem chega primeiro? | durações e etapas | SVG, v8_f11.py:82 | círculos numerados e setas; selo ESTIMATIVA/MEDIDO
13 Matriz de pontos | f.8 (12 funções x 8 fornecedores) | quem cobre o quê? | item x categoria, 3 estados | SVG, v8_f08.py:36; motor_v6_base.py:211 | sem borda de célula; só fios horizontais; totais no pé
14 Tabela de número grande + prova | f.10 (5 pontos fortes) | o que prova? | 1 número por afirmação | SVG, v8_f10.py:66 | sem caixa: fio grosso no topo, fio fino entre linhas, número alinhado à direita
15 Tabela de fios (premissas, medido) | f.15, f.35 "O que medimos" | de onde vem a conta? | mín/provável/máx | SVG/HTML nas folhas | sem borda externa nem zebra
16 Perguntas e respostas em linhas | f.36 | o que ficou? | 5 pares + peça única azul | v8_f33.py:41, v8_f35.py:45 | pergunta itálica cinza, resposta em tinta, folha citada em coluna
17 Quatro a seis blocos com filete | f.18 (6 frentes), f.10 (rodapé) | quanto de cada frente? | número + rótulo + 2 linhas | HTML .cartao, v11.html:37-39; motor_v8.py:284 | NO v11 "cartão" = só filete de 1,1 pt no topo, sem caixa; só .cartao.navy tem fundo (v11.html:40)
18 Mapa de blocos sobre linhas | f.2 (contratos cobrindo 9 áreas) | quantas contratações? | cobertura por faixas de linhas | SVG, v8_f02.py:64 | contar blocos = contar contratos; bloco com borda fina (usa caixa)
19 Raias | f.16 (quem decide/constrói/esteira) | quem faz cada passo? | etapas por responsável | SVG, motor_v8.py:185; v8_f16.py:52 | fundo cinza claro e fio de 1,4 px; caixas pequenas (usa caixa)

## Arquitetura (f.19 a 34): aqui o v11 usa caixa, em tom azul-cinza claro e 1 peça escura por desenho (motor_v8.py:191)
20 Camadas com número e registro lateral | f.19 | o que sustenta o quê? | pilha de 5 camadas + ADRs | v6_mR1.py | caixa + seta, ícone
21 Hub de 4 colunas com números | f.20 | por onde passa? | 4 peças + 4 satélites | v6_mR5.py | ícones em bolha, números no corpo
22 Fluxo com raias e retorno tracejado | f.21 a 27 | como o pedido anda? | caminho + volta | v6_mR2.py, v6_mR5.py | caixa clara, tracejado = previsto
23 Folha técnica densa (Eva, contêineres, segurança, esteira, torre) | f.28 a 33 | o que há dentro? | listas por grupo em 3 colunas, hub com foto, trilho vertical de etapas | arq/*/folha.html | caixa + lista em colunas; sem gráfico
24 Fluxo de cadeia com ícones (pessoa, ERP, cofre, selo) | f.24 | como o arquivo anda? | 5 passos | v6_mR5.py | bolha redonda em vez de caixa; faixa de 4 itens
25 Painel de cápsula e como acha | f.34 | como a busca devolve o trecho? | 3 blocos empilhados | v6_mR4.py | caixa + seta; 1 peça azul

## Estrutura de livro
26 Painel de capítulo em fundo marinho | só A5: p.6, 11, 19, 28, 32, 61 (lido no mosaico) | onde estou? | nº grande + título + índice | gerador A5 não lido | sem figura
27 Sumário e "resumo em 5 perguntas" | A5 p.2-3, p.5 | para onde vou? | lista título + folha | gerador A5 não lido | sem caixa
28 Capa e contracapa marinho (malha em perspectiva / circuito) | PDF 1 e 38 | abertura e fecho | título, nome, data | capa-v10.html, contracapa-v10.html (não lidos) | sem foto
29 Selo MEDIDO / ESTIMATIVA / PUBLICADO | f.1, 3, 11, 13, 35 | quanto confiar? | natureza do número | motor_v8.py:165 | só contorno de 0,8 pt, sem fundo
Não achei no v11: citação em destaque, mapa geográfico, texto em colunas corridas. v8_citacoes.py lista citações de folha ("folha 11"), não citação de pessoa.

## (a) Vocabulário base (14): 1 faixa de números, 2 waffle, 3 barras ordenadas com destaque, 4 barra em 3 estados com colunas, 5 cheia x vazada com faixa e ponto, 7 colunas por semana, 8 linha com rótulo direto, 9 régua de prazo, 10 trilho de estações, 11 cadeia em 3 colunas, 13 matriz de pontos, 14 tabela número grande + prova, 17 blocos com filete, 26 painel de capítulo.
## (b) Nenhum template atual nosso tem: 2, 3, 4, 5, 7, 8, 9, 10, 11, 13, 14, 26 (os nossos só têm cartão, filete, tabela e KPI; o 1 e o 17 existem em forma de KPI e filete, mas sem o herói e a unidade menor).
## (c) Regras de composição do v11
R1 Uma cor só para o dado, cinza para o resto: f.17 (todas as barras cinza, Lumina em azul), f.9, f.5; herói sempre #153d63 (v11.html:24); estimativa não ganha cor, ganha contorno vazado (f.12, 15, 35).
R2 Espaço, filete e tipografia no lugar de caixa: f.10 (tabela sem moldura), f.8 (matriz só com fios), f.5 (cadeias como tabela de fios); fundo cheio só em 1 peça por folha (f.36 "O que vem", f.16 passo 1).
R3 Mesma ordem em toda folha de dado: pergunta em itálico cinza, manchete 21,5 pt, faixa de números, UM desenho, 1 parágrafo de 150 mm, fecho com fio de 11 mm; espaçadores elásticos repartem a sobra (v11.html:11-14, 17, 19, 32-35); evidência f.1, 5, 13.
