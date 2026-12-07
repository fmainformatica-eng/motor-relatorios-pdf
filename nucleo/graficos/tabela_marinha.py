"""Tabela com cabecalho marinho, filetes finos e numeros alinhados a direita, sem caixa (relatorio ABRALOG, MAPA-figuras R2).

O cabecalho e uma faixa de uma linha, nao conta como peca de fundo cheio da folha; se a folha ja tiver kpi_marinho ou
painel_capitulo e o Owner quiser so uma peca marinha, use cabecalho="claro" (titulo em marinho sobre filete).
Coluna toda numerica alinha a direita sozinha; 'alinhar' em cada coluna manda se precisar. Celula numerica (int/float)
sai em pt-BR. Em tela estreita (ate 600 px) cada linha empilha em pares rotulo e valor.
"""
import re

from . import Tela, casas_de, css_base, esc, exigir_itens, num, _n

NOME = "tabela_marinha"
PERGUNTA = "Qual e o valor de cada item?"
DADO = ("colunas (texto ou {titulo, alinhar 'esq'/'dir', largura}) e linhas (listas); opcionais linha_total, "
        "cabecalho ('marinho' ou 'claro'), nota")
EXEMPLO = {
    "colunas": ["Linha de exemplo", {"titulo": "Quantidade", "alinhar": "dir"}, {"titulo": "Prazo médio", "alinhar": "dir"},
                {"titulo": "Variação", "alinhar": "dir"}],
    "linhas": [
        ["Atendimento ao cliente", 420, "2,1 dias", "+4%"],
        ["Pedidos de compra", 1240, "3,4 dias", "-2%"],
        ["Expedição e entrega", 865, "1,8 dia", "+11%"],
        ["Total", 2525, "2,4 dias", "+4%"],
    ],
    "linha_total": True,
    "nota": "Dados de exemplo, fictícios.",
}
_NUMERICO = re.compile(r"^[+\-]?\s*(R\$\s*)?\d[\d.,\s]*\s*(%|[A-Za-zÀ-ú]{1,8}\.?)?$")


def css(fmt):
    p = "1.5mm 2mm" if fmt == "a4" else "1mm 1.6mm"
    return css_base(fmt) + (
        ".gr-tabela_marinha .tm{width:100%%;border-collapse:collapse;font-size:var(--pt-cartao-titulo);line-height:1.3;"
        "color:var(--c-texto);font-variant-numeric:lining-nums tabular-nums;}"
        ".gr-tabela_marinha .tm th{background:var(--c-titulo);color:var(--c-branco);font-weight:600;text-align:left;"
        "vertical-align:bottom;padding:%(p)s;-webkit-print-color-adjust:exact;print-color-adjust:exact;}"
        ".gr-tabela_marinha .tm.tm-claro th{background:none;color:var(--c-titulo);font-weight:700;"
        "border-bottom:var(--pt-filete-titulo) solid var(--c-titulo);}"
        ".gr-tabela_marinha .tm td{padding:%(p)s;vertical-align:top;border-bottom:var(--pt-filete-fino) solid var(--c-fio);}"
        ".gr-tabela_marinha .tm .d{text-align:right;}"
        ".gr-tabela_marinha .tm tbody tr:last-child td{border-bottom:var(--pt-filete-titulo) solid var(--c-titulo);}"
        ".gr-tabela_marinha .tm .tot td{font-weight:700;color:var(--c-titulo);}"
        ".gr-tabela_marinha .tm-nota{margin:2mm 0 0;font-size:var(--pt-rodape-fonte);line-height:var(--ent-rodape-fonte);"
        "color:var(--c-texto-pequeno);}"
        "@media screen and (max-width:600px){.gr-tabela_marinha .tm,.gr-tabela_marinha .tm tbody,"
        ".gr-tabela_marinha .tm tr,.gr-tabela_marinha .tm td{display:block;width:auto;}"
        ".gr-tabela_marinha .tm thead{display:none;}"
        ".gr-tabela_marinha .tm tr{padding:1.5mm 0;border-bottom:var(--pt-filete-fino) solid var(--c-fio);}"
        ".gr-tabela_marinha .tm td,.gr-tabela_marinha .tm tbody tr:last-child td{display:flex;justify-content:space-between;"
        "gap:4mm;border-bottom:0;padding:.7mm 0;text-align:right;}"
        ".gr-tabela_marinha .tm td::before{content:attr(data-l);flex:none;font-weight:600;color:var(--c-titulo);text-align:left;}}"
        % {"p": p}
    )


def _coluna(c, i):
    if isinstance(c, str):
        c = {"titulo": c}
    if not isinstance(c, dict) or not str(c.get("titulo", "")).strip():
        raise ValueError(f"{NOME}: coluna {i + 1} precisa de 'titulo'")
    if c.get("alinhar") not in (None, "esq", "dir"):
        raise ValueError(f"{NOME}: coluna '{c['titulo']}' alinhar deve ser 'esq' ou 'dir'")
    return c


def html(dados, fmt, largura_mm=None, **opts):
    T = Tela(fmt, largura_mm)
    cols = [_coluna(c, i) for i, c in enumerate(exigir_itens(dados, "colunas", NOME, minimo=2, maximo=8))]
    linhas = exigir_itens(dados, "linhas", NOME)
    cab = opts.get("cabecalho", dados.get("cabecalho", "marinho"))
    if cab not in ("marinho", "claro"):
        raise ValueError(f"{NOME}: cabecalho deve ser 'marinho' ou 'claro'; veio {cab!r}")
    n = len(cols)
    for k, l in enumerate(linhas):
        if not isinstance(l, (list, tuple)) or len(l) != n:
            raise ValueError(f"{NOME}: linha {k + 1} deve ter {n} celulas (uma por coluna); veio {l!r}")
    celulas = [[("" if v is None else v) for v in l] for l in linhas]
    casas = casas_de([v for l in celulas for v in l if isinstance(v, (int, float)) and not isinstance(v, bool)], dados)
    texto = [[num(v, casas) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v) for v in l] for l in celulas]
    alinh = []
    for j, c in enumerate(cols):
        if c.get("alinhar"):
            alinh.append(c["alinhar"] == "dir")
        else:
            vals = [l[j].strip() for l in texto if l[j].strip() not in ("", "-")]
            alinh.append(bool(vals) and all(_NUMERICO.match(v) for v in vals))
    pesos = [c.get("largura") for c in cols]
    grupo = ""
    if any(p is not None for p in pesos):
        if not all(isinstance(p, (int, float)) and not isinstance(p, bool) and p > 0 for p in pesos):
            raise ValueError(f"{NOME}: 'largura' deve ser numero positivo em todas as colunas ou em nenhuma")
        s = sum(pesos)
        grupo = "<colgroup>" + "".join(f'<col style="width:{p / s * 100:.2f}%">' for p in pesos) + "</colgroup>"
    cabeca = "".join(f'<th class="{"d" if a else ""}">{esc(str(c["titulo"]))}</th>' for c, a in zip(cols, alinh))
    total = bool(dados.get("linha_total"))
    corpo = ""
    for k, l in enumerate(texto):
        cls = ' class="tot"' if total and k == len(texto) - 1 else ""
        tds = "".join(f'<td class="{"d" if a else ""}" data-l="{esc(str(c["titulo"]))}">{esc(v)}</td>'
                      for v, c, a in zip(l, cols, alinh))
        corpo += f"<tr{cls}>{tds}</tr>"
    nota = f'<p class="tm-nota">{esc(str(dados["nota"]))}</p>' if dados.get("nota") else ""
    return (f'<div class="gr gr-tabela_marinha" style="max-width:{_n(T.W)}mm"><table class="tm{" tm-claro" if cab == "claro" else ""}">'
            f'{grupo}<thead><tr>{cabeca}</tr></thead><tbody>{corpo}</tbody></table>{nota}</div>')
