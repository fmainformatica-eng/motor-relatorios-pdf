# Achados recorrentes da banca

Defeitos que mais voltaram em 7 rodadas de banca de um relatório de oportunidade de 10 folhas A4 deitado. Cada um traz a regra de prevenção em uma linha. Leia antes de escrever o conteúdo.

## 1. Visual com cara de IA

- Caixa arredondada com listra grossa na borda. Regra: canto reto em tudo; raio só em selo.
- Tile com fundo, moldura e ícone. Regra: tile é número sobre linha fina, sem fundo.
- Bloco cinza com ícone decorativo. Regra: sem ícone que só enfeita; sem bloco cinza de fundo.
- Painel emoldurado em todo canto. Regra: painel é título com linha fina embaixo, sem moldura.
- Maiúsculas em título longo. Regra: maiúsculas só em rótulo de até 40 caracteres.
- Texto dentro de SVG (rótulo de gráfico em fonte minúscula). Regra: nenhum texto dentro de SVG; rótulo em HTML, no mínimo 7,5 pt.

## 2. Texto cortado, encostado ou fora do lugar

- Último cartão ou linha de tabela encostado na borda do painel. Regra: folga mínima entre o fim do conteúdo e a borda, medida pelo verificador.
- Rótulo de gráfico cruzando linha de grade ou barra. Regra: rótulo dentro da barra em branco ou deslocado do traço; nunca sobre ele.
- Título de cartão em duas linhas desalinhando o corpo dos vizinhos. Regra: altura fixa de título, ou título curto o bastante para uma linha.
- Blocos vizinhos com alturas diferentes. Regra: grade de linhas iguais, mesma altura mínima por bloco.
- Vazio morto no fim do painel ou entre colunas. Regra: ajustar a altura ao conteúdo e dar a sobra ao gráfico.
- Captura que corta o conteúdo. Regra: janela de captura maior que a soma das folhas.

## 3. Número sem base

- Número sem fonte ou sem marca. Regra: todo número tem id, fonte arquivo:linha e marca medido ou estimativa em numeros.json.
- Estimativa que parece medida, ou declaração que parece medição. Regra: a marca vem colada ao número impresso.
- Faixa de valores sem dizer o que separa os extremos. Regra: toda faixa explica em uma frase a origem de cada ponta.
- Cifra de ganho de tempo ou de custo sem base. Regra: sem base medida, escrever hipótese a medir, sem unidade inventada.
- Número aproximado em um lugar e exato em outro. Regra: uma só forma por grandeza, em todas as folhas.

## 4. Mesma grandeza com valores diferentes

- Dois valores para o mesmo fato em folhas distintas, por base ou janela de datas diferente. Regra: um id por grandeza; o texto usa {{n:id}}, nunca o número digitado.
- Duas medições concorrentes do mesmo fato. Regra: reconciliar antes de imprimir ou rotular como mínimo registrado.
- Dois "ganhos" ou "saldos" com bases distintas lado a lado. Regra: nomear cada conta e, se o leitor puder subtrair e chegar a outro valor, escrever a ponte entre os dois.

## 5. Conta que não fecha

- Contagem que mistura unidades (ofertas, entradas, caminhos). Regra: o total impresso é a soma das parcelas, na mesma unidade.
- Soma de partes que o leitor refaz e não bate. Regra: o verificador refaz toda soma impressa; resto por arredondamento vai em nota.
- Mesmo número com outro significado em outra folha. Regra: nenhum número coincide com outro de sentido diferente sem rótulo que os separe.
- Sinal de menos colado como hífen. Regra: usar "-R$ 1.000" ou o sinal de menos, nunca "R$ -1.000".

## 6. Afirmação mais forte que a fonte

- Medida parcial apresentada como total (só uma parte do sistema medida). Regra: dizer o que foi medido e o que ficou de fora.
- Ausência na busca virando "não existe" ou "nicho livre". Regra: "nenhum achado na busca feita; não é prova de ausência".
- Item que a regra do edital ou do mercado não exige virando exigência. Regra: citar o que a fonte pede, nada além.
- Fornecedor ou caso descrito com categoria mais larga que a da fonte. Regra: usar a classificação da fonte, palavra por palavra.
- Prazo, requisito ou condição lidos ao contrário ("até 12 meses de" ambíguo). Regra: reescrever a condição na forma que não admite a leitura inversa.
- Contraponto escondido (ano ou subgrupo que contradiz a média). Regra: quem conhece o assunto acha o contraponto, então ele entra no texto.
- Dado de imprensa ou declarado tratado como oficial. Regra: marcar a origem junto do número.
- Valor teto lido como valor a receber. Regra: título diz "teto por projeto" e o que não é receita.

## 7. Título promete mais que a folha

- Título que anuncia assunto que a folha não traz (um tema no título, outro no corpo). Regra: reler o título depois de escrever a folha.
- Título que mistura dois assuntos em uma folha. Regra: uma ideia por folha, entendida em 10 segundos.
- Subtítulo em forma de pergunta que repete o título. Regra: cortar.
- Faixa que sobe o cenário mais alto como manchete. Regra: manchete usa a faixa honesta, com a condição.

## 8. Jargão e sigla

- Sigla ou termo técnico sem tradução (finanças, tecnologia, logística, regulamento). Regra: traduzir na primeira vez; uma legenda por folha para o que sobrar.
- Sigla usada antes da legenda que a explica. Regra: a legenda vem antes, ou repete no rodapé da folha.
- Código interno impresso como rótulo. Regra: rótulo com nome, nunca código de estudo.

## 9. Texto que enfraquece

- Ressalva solta, tom de desculpa ("só", "não prova", "depende de"). Regra: dizer o que se mediu e o que vem a seguir, sem pedir licença.
- Frase que o leitor vira contra o documento ("nenhum concorrente identificado" lido como "ninguém quer"). Regra: reescrever como perfil, sem soar contra a tese.

## 10. Densidade

- Tabela larga (6 ou mais colunas) mais cartões de 4 campos. Regra: no máximo 4 colunas por tabela e 3 campos por cartão.
- Três assuntos em uma folha, em corpo miúdo. Regra: dividir a folha ou cortar o assunto que repete.
- Mesmo conteúdo em duas folhas. Regra: uma folha dona do assunto e as outras só apontam para ela.
- Muitos "não consta" repetidos em uma tabela. Regra: legenda única e célula vazia.

## 11. Estilo e conformidade

- Travessão, nome de pessoa, assunto contratual, "ambiente dev" ausente. Regras fixas: sem travessão; sem nome de pessoa (usa "a diretoria"); nada contratual; escrever "ambiente dev" onde o sistema roda em teste.
- Termo próximo de contratual (opção, contrapartida) que descreve edital e não a empresa. Regra: manter só se descrever a regra do edital, sem comentar contrato da empresa.
- Nome de uma coisa para duas (um mesmo termo para subvenção e crédito). Regra: um nome por coisa, diferente do vizinho.
