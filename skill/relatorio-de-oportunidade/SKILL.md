---
name: relatorio-de-oportunidade
description: Monta o relatório de oportunidade em PDF A4 deitado, lido por um dono de empresa, pelo motor pdf-lumina (numeros.json, conteudo.json, template, verificador e banca). Use com "relatório de oportunidade", "documento para o dono da empresa", "vale investir, quanto custa, em quanto tempo", "refaz o relatório com número e fonte". Não use para folha técnica de uma página, documento interno com proposta de gasto, desenho de resposta no chat nem para PDF solto sem número e fonte.
---

# Relatório de oportunidade

O que é automático é a mecânica: ler os números, montar o PDF, conferir regra por regra e medir. A parte da IA é escrever o conteúdo e decidir o achado: que ideia cada folha defende, que número entra e com que palavra. Nada disso o motor faz sozinho.

## Antes de escrever

1. Leia `banca/regua.md` e `banca/achados-recorrentes.md` inteiros. Eles dizem o que a banca cobra e o que mais voltou.
2. Confirme com o Owner, em uma pergunta de múltipla escolha, quem lê e que pergunta o documento responde.
   - Padrão: quem lê é o dono da empresa. A pergunta é: vale investir, quanto custa, em quanto tempo.
   - Só mude o padrão com a resposta dele. Sem resposta, siga o padrão e diga que seguiu.
3. Escreva um plano curto da frente (objetivo, passos, pronto quando) e releia a cada passo.
4. Decida o achado: a conclusão de cada folha em uma frase, uma ideia por folha, entendida em 10 segundos. O título de cada folha diz essa conclusão e não promete mais do que a folha mostra.

## Passo 1: numeros.json primeiro

Nenhum número aparece no texto antes de existir em `numeros.json`. Cada número tem:

- `id`: nome curto e estável (a mesma grandeza usa sempre o mesmo id).
- `valor`: o número.
- `marca`: `medido` ou `estimativa`.
- `fonte`: `arquivo:linha`, conferida de fato no turno.

Regras:

- Número sem fonte ou sem marca faz o motor falhar. Não contorne.
- Declaração de alguém é `estimativa` (ou rótulo próprio), nunca `medido`.
- Soma, diferença e percentual são calculados a partir de outros ids, não digitados.
- Nome, valor ou trecho de dado real não entra em repositório público: use só o que o Owner liberou, e dado fictício nos exemplos.

## Passo 2: conteudo.json com {{n:id}}

Escreva o texto de cada folha em `conteudo.json`. Todo número do texto é `{{n:id}}`, nunca digitado. Assim a mesma grandeza tem o mesmo valor em todas as folhas e o verificador acha o que diverge.

Ao escrever, aplique `banca/achados-recorrentes.md`: sem travessão, maiúsculas só em rótulo de até 40 caracteres, jargão traduzido na primeira vez, nenhuma afirmação mais forte que a fonte, sem nome de pessoa (use "a diretoria"), nada contratual, "ambiente dev" onde couber, e uma fonte e uma marca ao lado de cada número.

## Passo 3: montar

Na pasta do repositório:

```
python nucleo/relatorio.py <template> <conteudo> <numeros> <saida>
```

Exemplo: `python nucleo/relatorio.py templates/relatorio/oportunidade.json meu/conteudo.json meu/numeros.json saida/`. O comando é do motor; se faltar um id, uma fonte ou uma marca, ele para com a mensagem do que falta.

## Passo 4: verificador

```
python nucleo/verificar.py saida/oportunidade.pdf
```

Corrija até zero falhas e código de saída 0. O verificador pega travessão, fonte abaixo de 8,5 e 7,5 pt, estouro, cartão vazio, palavra proibida, soma que não fecha, código interno, número que diverge e canto reto. Corrija a causa no conteudo.json ou no template, não no PDF.

## Passo 5: banca

Só chame a banca com o verificador verde. Não use banca para achar o que o verificador acha.

- Duas duplas novas por rodada, prompts-base em `banca/regua.md`: dono da empresa com diretor de arte, conferente com editor de texto.
- Cada revisor recebe o caminho do PDF, de `numeros.json` e de `conteudo.json` (o conferente e o editor), e a régua. Nunca a sua opinião nem a rodada anterior.
- A nota da rodada é a média. Meta: 8 ou mais, sem achado de fato em aberto.
- Máximo de 3 rodadas. Corrija os achados, rode de novo o verificador, e só então chame a próxima rodada com revisores novos.
- Terminadas as 3 rodadas sem 8, entregue o que há com o laudo e diga o que falta. Não entregue como pronto.

## Antes de entregar

- Verificador verde e laudo da última rodada com média igual ou acima de 8.
- Conferido no PDF final, folha por folha, não só no JSON.
- Dado de empresa, cliente, pessoa e valor real só em repositório privado, nunca no público.
- Diga ao Owner o que foi medido e o que é estimativa, e o que ficou de fora.

## Arquivos

- `banca/regua.md`: notas, critérios e prompts de revisor.
- `banca/achados-recorrentes.md`: defeitos que mais voltaram e a regra de prevenção.
- `nucleo/numeros.py`, `nucleo/relatorio.py`, `nucleo/verificar.py`: números, montagem e conferência.
- `templates/relatorio/oportunidade.json`: o molde das folhas.
