# MAPA do padrao v11 (A4) e A5 do TCC Lumina, 06/12/2026

Fonte: leitura do agente a5e4bb655c5f014f1 em 06/12/2026. Numeros e arquivo:linha lidos por ele, nao reconferidos por mim.
Base: A4 = C:/Eleva/estudos/tcc-lumina-20261204/visual-v11 | A5 = .../visual-v10-a5 | DS = ~/.claude/skills/design-system-pdf-lumina

## Cadeia que gera o PDF
- A4: `python -X utf8 montar_v10b.py` (montar_v10b.py:4-5,130-135). Motor_v8 + CSS de identidade_v9.py:87-153, Edge com flags de v10.py:81-96. Miolo 30 pag; 7 folhas avulsas do kit folha-tecnica (:38-61); pymupdf monta 38 pag (:106-114).
- A5: `python -X utf8 a5_fluxo.py render` (a5_fluxo.py:6-7,928). Mesmo motor e identidade; layout W=140 mm, zoom 121/W (:62,212); piso de letra a5.py:32-40; cabecalho e folio desenhados depois com pymupdf (:770-793,912-918).
- A5 vigente: visual-v10-a5/tcc-lumina-v10-a5.pdf, miolo 62 pag, 06/12 00:03, r13 fechada (HANDOFF-tcc-lumina-a5.md:1). Com capa: -leitura.pdf, 64 pag. r14 e so levantamento.

## DEFEITO a nao herdar
- O miolo usa OpenSans-VF.ttf (identidade_v9.py:10-11) e o Edge o embute como Type3: 362 fontes Type3 no A4 v11. So as 7 avulsas tem TrueType real (fontes estaticas, kit base.css:2-4).
- A prova do TCC aceita Type3 como "Open Sans" (PROVAS-v11.txt f; PROVAS-a5-r13.txt:2). O nucleo novo usa as fontes ESTATICAS (Regular, SemiBold, Bold, Italic) e a prova exige fonte nomeada e embutida.

## CSS do padrao A4
- Margens: 20 mm laterais, 13 mm topo, 11 mm pe (identidade_v9.py:94-95).
- Manchete 21,5 pt; corpo 10 a 10,5 pt; numero grande 27 pt; cabecalho 6,8 pt; rodape 7,1 pt; selo 6,5 pt (:99-129).
- Sem classe de legenda no A4; "Figura c.n" existe so no A5 (a5_fluxo.py:239,315).

## A5 (espiral, paridade)
- Impar: 17 mm a esquerda; par: 17 mm a direita; topo 10, pe 18 (a5_fluxo.py:192-194). Folio na borda externa (:917).
- Sem pagina branca no miolo; total impar aceito (DS tokens/a5.json:122-128). Abertura de capitulo nao forca pagina impar (LEVANTAMENTO-r14.md:10-22).
- Corpo A5 8,5 pt, menor letra 7,5 pt.

## Medido (vazio = sobra no pe + maior faixa interna acima de 12 mm)
- A4 p6 texto: 7% | menor letra 6,8 pt. A4 p2: 13% | 6,5 pt (selo). A5 p7 texto: 3% | 7,5 pt. A5 p8: 20%.
- Imagens: C:/Eleva/padroes/pdf-lumina/ref/ (v11-a4-p01,p02,p06,p20; a5-p01,p02,p06; 70 dpi).

## O que ja e token no DS e o que falta
- Tem: cores, Open Sans, escala por papel, margens A4/A5, componentes de capa, folio, numero grande, figura, folha tecnica (componentes.json).
- Falta para DOCUMENTO de 1 a 4 folhas: tabela, KPI em fileira, caixa de decisao, linha do tempo, passos, estado, titulo de secao, lead, cartao. Hoje so CSS em documento-diretoria template.html:38-100 e identidade_v9.py:121-132.
- Falta para FOLHA TECNICA: cartao, faixa, grade, hub e as cores #b3c2d0 e #8a9eb1 (kit/base.css:18-45).

## Conflitos do template documento-diretoria com o DS
- Source Serif e Source Sans (template.html:2,16-17), vermelho #b12429 (:15) e @page 12/15/11 mm (:129). O DS manda Open Sans, marinho #153D63, petroleo #156082.

## Tipos
- "estudo" e "caderno" no DS sao CONTEXTO, nao tipo (SKILL.md:3, regras.md:23, componentes.json:238).
- Tipos A proposta, B estudo, C parecer, D estado existem so em documento-diretoria/references/tipos.md:6-11.

## Decisoes para o nucleo
1. Fontes estaticas Open Sans embutidas (nada de VF); a prova barra Type3.
2. Tokens do DS viram CSS por formato (A4 e A5); componentes de documento e folha tecnica entram como CSS do nucleo, nao como token novo no DS (o DS nao e alterado neste plano).
3. Margens A4 do padrao v11 (20/13/11 mm) e A5 com espiral 17 mm alternando por pagina.
