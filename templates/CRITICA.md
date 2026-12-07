# Critica dos templates de PDF com o Impeccable (ordem do Owner, 06/12/2026)

Vale para documento A a D e folha tecnica, em A4 e A5. A critica olha o MOLDE, nao o conteudo de uma entrega.
Padrao do Impeccable: `~/.claude/skills/impeccable/reference/critique.md` (modo critique) e `critique-rubric.md`.

## 1. Mecanica (automatica)
- `montar.py` e `folha.py` rodam `nucleo/critica.py` depois do verificador e imprimem `critica (impeccable detect): limpo`, ou os achados.
- Cada achado sai marcado `real` (vale para o PDF) ou `ruido` (o detect mede tela: pt lido como px, Open Sans que o DS manda).
- Nao derruba o RESULTADO do verificador. Com `--critica-estrita`, achado real faz sair com codigo 3.
- Manual: `python nucleo/critica.py <html>` (`--json` para ler por programa). Regra nova de ruido entra na tabela RUIDO de critica.py.

## 2. Qualitativa (um agente por template)
- Quem roda: agente com a skill impeccable, modo `critique`, no modo delegado de leitura (critique.md, "Read-only or delegated run"): sem editar nada, sem live-server, com a linha `Questions skipped: delegated run`.
- Entrega ao critico, por template (A, B, C, D, folha): o HTML de `amostras/<template>-a4.html`, os PNG `amostras/png/<template>-a4-p*.png` (todas as folhas) e, se mudou o A5, o `-a5-p01.png`.
- Rubrica: `critique-rubric.md`, com a carga cognitiva (8 itens, no maximo 4 itens por grupo) e as 10 heuristicas. Em papel marque n/a: 1 (status), 3 (controle), 9 (recuperacao de erro). Persona: diretor com 2 minutos; leitor de celular a 375 px.
- Olhar fixo do PDF: o que o leitor decide na primeira dobra, ordem de leitura, numeros e notas que se confundem, folha vazia, peso do trecho decisivo.
- Devolve: veredito de especificidade, 3 a 5 achados com a regiao da folha (cabecalho, faixa de numeros, secao N, rodape de fontes) e gravidade P0 a P3.

## 3. Achado vira ajuste no molde
- Corrige-se em `templates/<tipo>/*.json`, `nucleo/blocos.py` ou nos tokens (so com o Owner), nunca editando o PDF nem o HTML gerado.
- Depois do ajuste: regenerar as amostras, rodar o verificador e a critica mecanica e repetir a qualitativa so na regiao tocada.
- Achado de conteudo da amostra (texto ficticio) nao e do molde: anotar e seguir.
- Rodar a qualitativa sempre que o molde mudar (bloco novo, tipo novo, ajuste de vao ou corpo) e antes do Opus do passo 7.
