"""Matriz de itens por portas (ou criterios): cada celula leva uma marca cheia, meia ou vazia, so fios horizontais."""
from . import Tela, _n, exigir_dict, exigir_itens, exigir_texto
from . import _relatorio as R

NOME = "matriz_portas"
PERGUNTA = "Qual item passa por qual porta?"
DADO = ("portas[2 a 6 titulos de coluna], itens[{rotulo, marcas[uma por porta: 'cheia', 'meia' ou 'vazia']}], "
        "legenda[3 textos, na ordem cheia, meia, vazia] opcional, totais[{valor, id?}] (um por porta) e total_rotulo opcionais. "
        "A peça não soma: o total chega pronto; com 'id' de numeros.json vai em <span data-n>.")
EXEMPLO = {
    "portas": ["Porta Alfa", "Porta Beta", "Porta Gama", "Porta Delta"],
    "legenda": ["atende por inteiro", "atende em parte", "não atende"],
    "itens": [
        {"rotulo": "Item 1, cadastro de pedidos", "marcas": ["cheia", "cheia", "meia", "vazia"]},
        {"rotulo": "Item 2, acompanhamento", "marcas": ["cheia", "meia", "vazia", "vazia"]},
        {"rotulo": "Item 3, relatório mensal", "marcas": ["meia", "cheia", "vazia", "cheia"]},
        {"rotulo": "Item 4, integração com planilhas", "marcas": ["vazia", "meia", "vazia", "meia"]},
        {"rotulo": "Item 5, alertas por e-mail", "marcas": ["cheia", "vazia", "meia", "vazia"]},
    ],
    "total_rotulo": "itens atendidos por inteiro",
    "totais": [{"valor": "3"}, {"valor": "2"}, {"valor": "0"}, {"valor": "1"}],
}
MARCAS = ("cheia", "meia", "vazia")
COL_MM = 26.0


def css(fmt):
    return R.css_comum(NOME, fmt) + (
        ".gr-matriz_portas .mx-lg{display:flex;flex-wrap:wrap;gap:1mm 5mm;margin:0 0 2mm;}"
        ".gr-matriz_portas .mx-lg span{display:inline-flex;align-items:center;gap:1.6mm;}"
        ".gr-matriz_portas table{border-collapse:collapse;table-layout:fixed;}"
        ".gr-matriz_portas th{font-size:%(c)spt;line-height:1.2;font-weight:600;color:var(--c-titulo);text-align:center;"
        "vertical-align:bottom;padding:0 .8mm 1.4mm;border-bottom:var(--pt-filete-titulo) solid var(--c-titulo);}"
        ".gr-matriz_portas th.r{text-align:left;padding-left:0;}"
        ".gr-matriz_portas td{padding:1.3mm .8mm;border-bottom:.5pt solid var(--c-fio);text-align:center;vertical-align:middle;"
        "font-size:%(c)spt;line-height:1.2;}"
        ".gr-matriz_portas td.r{text-align:left;padding-left:0;padding-right:2mm;color:var(--c-texto);}"
        ".gr-matriz_portas tr.t td{border-bottom:0;border-top:.5pt solid var(--c-titulo);padding-top:1.4mm;font-size:12pt;"
        "font-weight:700;color:var(--c-titulo);}"
        ".gr-matriz_portas tr.t td.r{font-size:%(c)spt;font-weight:600;color:var(--c-texto);}"
        ".gr-matriz_portas .m{display:inline-block;width:3.2mm;height:3.2mm;vertical-align:middle;"
        "border:.6pt solid var(--c-titulo);}"
        ".gr-matriz_portas .m.cheia{background:var(--c-titulo);}"
        ".gr-matriz_portas .m.meia{position:relative;background:var(--c-branco);}"
        ".gr-matriz_portas .m.meia:before{content:'';position:absolute;left:0;top:0;bottom:0;width:50%%;background:var(--c-titulo);}"
        ".gr-matriz_portas .m.vazia{border-color:color-mix(in srgb,var(--c-texto-pequeno) 55%%,transparent);background:var(--c-branco);}"
        % {"c": R.CORPO_PT}
    )


def _marca(estado, rotulo=""):
    return f'<span class="m {estado}" role="img" aria-label="{estado}{(": " + rotulo) if rotulo else ""}"></span>'


def html(dados, fmt, largura_mm=None, **opts):
    """Matriz de portas: legenda das 3 marcas, uma coluna por porta, uma linha por item e total opcional ao pé."""
    T = Tela(fmt, largura_mm)
    exigir_dict(dados, NOME)
    portas = exigir_itens(dados, "portas", NOME, minimo=2, maximo=6)
    for i, p in enumerate(portas, 1):
        exigir_texto(p, f"{NOME} porta {i}")
    n = len(portas)
    itens = exigir_itens(dados, "itens", NOME)
    leg = dados.get("legenda") or ["cheia", "meia", "vazia"]
    if len(leg) != 3:
        raise ValueError(f"{NOME}: 'legenda' precisa de 3 textos (cheia, meia, vazia)")
    cw = min(COL_MM, T.W * 0.62 / n)
    cg = f'<col style="width:{T.W - n * cw:.2f}mm">' + f'<col style="width:{cw:.2f}mm">' * n
    corpo = []
    for i, it in enumerate(itens, 1):
        if not isinstance(it, dict):
            raise ValueError(f"{NOME}: item {i} deve ser um dict com rotulo e marcas")
        rot = exigir_texto(it.get("rotulo"), f"{NOME} item {i}")
        ms = it.get("marcas")
        if not isinstance(ms, list) or len(ms) != n or any(m not in MARCAS for m in ms):
            raise ValueError(f"{NOME}: item {i} ({rot!r}) precisa de {n} marcas entre {MARCAS}; veio {ms!r}")
        celulas = "".join(f"<td>{_marca(m, p)}</td>" for m, p in zip(ms, portas))
        corpo.append(f'<tr><td class="r">{R.texto(rot)}</td>{celulas}</tr>')
    totais = dados.get("totais")
    rodape = ""
    if totais is not None:
        if not isinstance(totais, list) or len(totais) != n or any(not isinstance(t, dict) or "valor" not in t for t in totais):
            raise ValueError(f"{NOME}: 'totais' precisa de {n} dicts com valor (um por porta)")
        rodape = (f'<tr class="t"><td class="r">{R.texto(dados.get("total_rotulo") or "total")}</td>'
                  + "".join(f'<td>{R.valor(t["valor"], t.get("id"))}</td>' for t in totais) + "</tr>")
    lg = "".join(f"<span>{_marca(e)}{R.texto(exigir_texto(t, f'{NOME} legenda'))}</span>" for e, t in zip(MARCAS, leg))
    cab = '<th class="r"></th>' + "".join(f"<th>{R.texto(p)}</th>" for p in portas)
    return (f'<div class="gr gr-{NOME}" style="width:{_n(T.W)}mm"><div class="mx-lg miudo">{lg}</div>'
            f'<table style="width:{_n(T.W)}mm"><colgroup>{cg}</colgroup><thead><tr>{cab}</tr></thead>'
            f'<tbody>{"".join(corpo)}{rodape}</tbody></table></div>')
