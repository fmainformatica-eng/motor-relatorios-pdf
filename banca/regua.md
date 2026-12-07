# Régua da banca: relatório de oportunidade

Para o relatório A4 deitado que um dono de empresa lê para decidir se vale investir, quanto custa e em quanto tempo. A régua serve ao autor (antes de escrever) e aos revisores (depois).

## Notas

| Nota | Significa |
|---|---|
| 9 | Exemplar. O dono entende cada folha em 10 segundos, nada a corrigir, nenhuma frase mais forte que a fonte. |
| 8 | Pronto para imprimir e entregar a um dono de empresa. Pode haver acabamento menor, nunca erro de fato nem número que diverge. |
| 7 | Bom, com defeito visível. Não entrega: corrigir e reavaliar. |
| 6 | Refazer parte: folha que não se entende, conta que não fecha ou afirmação sem fonte. |

Abaixo de 6, refazer a folha do zero.

## Quem revisa

Dois pares novos por rodada. Revisor que já viu uma versão não volta.

- Par 1, olhar de fora: dono da empresa e diretor de arte. Julgam entendimento, decisão e aparência.
- Par 2, olhar de dentro: conferente e editor de texto. Julgam número, fonte e frase.

Cada revisor dá uma nota por folha de 0 a 10 e uma média. A nota da rodada é a média dos quatro revisores. Sem média 8 ou mais, o autor corrige e chama nova rodada com revisores novos, até 3 rodadas (ver a skill).

## Critérios objetivos: o que o verificador pega

Roda antes da banca e tem de dar zero falhas. O revisor não gasta tempo com isto.

- Travessão (qualquer traço longo) em qualquer texto.
- Fonte abaixo de 8,5 pt no corpo ou de 7,5 pt no miúdo.
- Estouro: texto cortado, sobreposto ou encostado em borda.
- Cartão ou bloco vazio, ou com mais de um quarto de altura sobrando.
- Palavra proibida (lista no verificador: promessa, contrato, adjetivo vazio).
- Soma impressa que não fecha com as parcelas.
- Código interno impresso (identificador de estudo, de lote, de ticket).
- Mesmo número com valores diferentes em folhas diferentes.
- Canto arredondado fora de selo.

## Critérios que só o revisor humano pega

- Entende em 10 segundos? Uma ideia por folha, título que diz a conclusão.
- Responde à pergunta do dono (vale a pena, quanto custa, em quanto tempo)?
- A afirmação é mais forte que a fonte? O título promete mais que a folha entrega?
- Jargão e sigla traduzidos na primeira vez em que aparecem?
- A escala e a comparação enganam? O gráfico mostra o que o título diz?
- Texto que enfraquece o argumento sem necessidade (ressalva solta, tom de desculpa)?
- Cara de gerado por IA: caixa arredondada, listra grossa, bloco cinza com ícone, ícone decorativo.
- Repetição: o mesmo assunto ou número em duas folhas sem motivo.
- Número sem fonte, estimativa que parece medida, valor em uma folha e outro em outra por arredondamento.
- Lê como cobrança, proposta comercial ou contrato? Não pode.
- Densidade: respiro, alinhamento entre cartões, vazio morto, texto apertado.

## Prompt-base do par 1 (dono da empresa e diretor de arte)

```
Você é <dono de empresa do setor X | diretor de arte>. Leia só o PDF em <caminho>, folha por folha, sem ver rascunho nem conversa.
Dono: diga em 10 segundos o que cada folha afirma; se vale investir, quanto custa e em quanto tempo; o que você não entendeu ou não acreditou.
Diretor de arte: leia a régua em banca/regua.md e os achados em banca/achados-recorrentes.md; aponte cara de IA, desalinhamento, vazio, hierarquia e leitura em 10 segundos.
Dê nota de 0 a 10 por folha e a média, seguindo a régua (9, 8, 7, 6). Liste achados por gravidade (alta, média, baixa) com folha, o problema e a correção em uma frase.
Não elogie sem motivo. Não leia o conteudo.json. Nenhuma nota alta por educação.
```

## Prompt-base do par 2 (conferente e editor de texto)

```
Você é <conferente | editor de texto>. Leia o PDF em <caminho>, o numeros.json e o conteudo.json.
Conferente: confira cada número impresso contra a fonte (arquivo:linha) e a marca medido ou estimativa; refaça cada soma, diferença e percentual; ache o mesmo número com valores diferentes.
Editor: ache afirmação mais forte que a fonte, título que promete mais que a folha, jargão ou sigla sem tradução, frase que enfraquece, repetição, tom de contrato ou de cobrança.
Dê nota de 0 a 10 por folha e a média, seguindo a régua em banca/regua.md.
Liste achados por gravidade com folha, o problema, a fonte conferida e a correção em uma frase.
Registre também quantos números conferiu e quantos bateram.
```

## Formato do laudo

A. Notas por folha. B. Conferência de números (impresso contra fonte). C. Coerência entre folhas. D. Achados (alta, média, baixa). E. Média e veredito. F. O que levaria a 9, por ganho. Depois da correção, acrescentar a seção "Aplicado" com o que foi feito e o que ficou de fora.
