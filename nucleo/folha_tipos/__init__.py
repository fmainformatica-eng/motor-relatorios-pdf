"""Registro dos tipos de diagrama da folha tecnica (T1 a T7 do PADRAO.md).

CONTRATO DO MODULO DE TIPO (um arquivo por tipo nesta pasta, nome do arquivo = valor de "subtipo" na config):
  NOME: str                      nome do subtipo (igual ao do arquivo), ex. "raias"
  PERGUNTA: str                  a pergunta que a folha responde, ex. "quem faz o que, em que ordem?"
  css(fmt) -> str                CSS so do desenho (fmt "a4" ou "a5"); inclui seu @media de celular; so var(--...) do token
  html(conteudo, cfg, fmt) -> str  HTML do desenho (texto escapado); levanta ValueError claro se o conteudo nao serve
  opcional: le_md(arq) -> dict   leitor de CONTEUDO.md; sem ele o tipo aceita so .json
Cabecalho, h1, catalogo, rodape, variaveis de pagina e o CSS comum ficam em folha.py; ajuste do tipo vem de
cfg["ajuste"][fmt] (ex. hub_mm, raias_mm). Pecas compartilhadas (marcador, faixa h2, legenda) estao em comum.py.
Descoberta automatica: basta criar nome_do_subtipo.py aqui; nao ha lista para editar neste arquivo.
"""
import importlib
import pkgutil
from pathlib import Path

# T1 a T7: nome do subtipo -> (codigo, pergunta). Reservados falham com mensagem clara ate o modulo existir.
RESERVADOS = {
    "hub": ("T1", "o que compoe isto?"),
    "raias": ("T2", "quem faz o que, em que ordem?"),
    "pipeline": ("T3", "em que ordem e o que barra?"),
    "zonas": ("T4", "onde mora?"),
    "camadas": ("T5", "o que depende do que?"),
    "aneis": ("T6", "o que protege o que, de fora para dentro?"),
    "matriz": ("T7", "como se comparam?"),
}
_NAO_TIPO = {"comum"}


def disponiveis():
    """{nome: modulo} dos tipos portados (modulos desta pasta que cumprem o contrato)."""
    out = {}
    for m in pkgutil.iter_modules([str(Path(__file__).parent)]):
        if m.name.startswith("_") or m.name in _NAO_TIPO:
            continue
        mod = importlib.import_module(f"{__name__}.{m.name}")
        faltam = [a for a in ("NOME", "PERGUNTA", "css", "html") if not hasattr(mod, a)]
        if faltam:
            raise ValueError(f"folha_tipos/{m.name}.py nao cumpre o contrato: falta {', '.join(faltam)}")
        if mod.NOME != m.name:
            raise ValueError(f"folha_tipos/{m.name}.py: NOME '{mod.NOME}' deve ser igual ao nome do arquivo")
        out[m.name] = mod
    return out


def obter(subtipo):
    """Modulo do subtipo ou ValueError que lista os disponiveis e os reservados."""
    ok = disponiveis()
    if subtipo in ok:
        return ok[subtipo]
    lista = ", ".join(f"{n} ({RESERVADOS[n][0] if n in RESERVADOS else '?'})" for n in ok)
    if subtipo in RESERVADOS:
        cod, perg = RESERVADOS[subtipo]
        raise ValueError(f"subtipo '{subtipo}' ({cod}, '{perg}') ainda nao portado para nucleo/folha_tipos/. Disponiveis: {lista}")
    raise ValueError(f"subtipo '{subtipo}' desconhecido. Disponiveis: {lista}. Reservados: {', '.join(n for n in RESERVADOS if n not in ok)}")
