# motor-relatorios-pdf

Núcleo em Python que monta PDF e HTML em A4 e A5 a partir de tokens de design (faixas mínimo, alvo e máximo) e verifica o resultado antes de entregar.

## Pastas

- `nucleo/`: código do motor (montagem, render, blocos, gráficos, verificador e tokens).
- `nucleo/fontes/`: Open Sans, licença OFL (ver `OFL.txt`).
- `nucleo/teste/`: scripts de prova e regressão. Saídas geradas não são versionadas.
- `templates/`: modelos de documento e de folha.
- `amostras/`: folhas e galerias de referência geradas pelo motor.
- `MAPA-v11.md` e `MAPA-figuras.md`: mapas do conteúdo e das figuras.

## Fora do repositório

Exemplos com dado real, pastas de referência com nomes de pessoas e saídas geradas ficam fora pelo `.gitignore`. Ver a seção de exclusões do `.gitignore`.

## Dependência externa

Os tokens de design ainda são lidos de um caminho fixo fora desta pasta (`nucleo/tokens.py` e `nucleo/verificar.py`). Correção pendente de decisão.
