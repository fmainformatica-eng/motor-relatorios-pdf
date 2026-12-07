"""T7 matriz: como se comparam N itens em M criterios? Grade linhas x colunas, cada celula com um marcador de
estado (anel = vazio, meio = parcial, cheio = completo) e, se quiser, uma nota curta.

Conteudo (.json): matriz{titulo, rotulo_linha?, colunas[nomes], legenda?[[estado,texto]], nota?,
  linhas[{nome, d?, celulas[estado ou {e, n}]}]}, mais catalogo e fontes (comuns da folha).
  estado = sim | parcial | nao; celulas tem uma entrada por coluna; 2 a 6 colunas e 3 a 9 linhas.
Config (ajuste[formato]): matriz_mm = altura do desenho; linha_pct = largura da coluna dos nomes.
"""
from .comum import ajuste, e, faixa

NOME = "matriz"
PERGUNTA = "como se comparam?"

_PADRAO = {"a4": {"matriz_mm": 126.0, "linha_pct": 30.0},
           "a5": {"matriz_mm": 72.0, "linha_pct": 34.0}}

_ESTADO = {
    "nao": '<circle cx="5" cy="5" r="3.6" fill="#fff" stroke="#153d63" stroke-width="1.3"/>',
    "parcial": '<circle cx="5" cy="5" r="3.6" fill="#fff" stroke="#153d63" stroke-width="1.3"/><path d="M5 1.4 A3.6 3.6 0 0 1 5 8.6 Z" fill="#153d63"/>',
    "sim": '<circle cx="5" cy="5" r="4.2" fill="#153d63"/>',
}
_ROTULO = {"nao": "vazio", "parcial": "parcial", "sim": "completo"}

CSS = """
.mxw{flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);}
.mx{width:100%;margin-top:2.5mm;border-collapse:collapse;table-layout:fixed;}
.mx th,.mx td{padding:0 1.4mm;vertical-align:middle;border-bottom:0.5pt solid var(--f-borda);}
.mx thead th{height:7mm;vertical-align:bottom;padding-bottom:1.4mm;border-bottom:1.1pt solid var(--c-titulo);text-align:center;
 font-size:var(--pt-cabecalho);line-height:1.15;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--c-titulo);}
.mx thead th:first-child{text-align:left;padding-left:0;}
.mx tbody th{text-align:left;padding-left:2.6mm;background:var(--c-fundo-cartao);border-left:1.4mm solid var(--c-titulo);}
.mx tbody th b{display:block;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);}
.mx tbody th span{display:block;margin-top:0.4mm;font-size:var(--pt-legenda);line-height:1.25;font-weight:400;color:var(--c-texto-pequeno);}
.mx td{text-align:center;}
.mx td .ce{display:flex;flex-direction:column;align-items:center;gap:0.5mm;}
.mx td .mk{width:3.6mm;height:3.6mm;}
.mx td i{font-style:normal;font-size:var(--pt-legenda);line-height:1.2;color:var(--c-texto-pequeno);}
.mx td .en{display:none;}
.mxn{margin:2mm 0 0;font-size:var(--pt-legenda);line-height:1.3;color:var(--c-texto-pequeno);}
@media screen and (max-width:700px){
 .mx{height:auto!important;display:block;} .mx thead{display:none;} .mx tbody{display:block;}
 .mx tr{display:flex;flex-wrap:wrap;gap:1mm 3mm;margin-bottom:2.5mm;border-bottom:0.5pt solid var(--f-borda);padding-bottom:2mm;}
 .mx tbody th{flex:1 0 100%;display:block;border-bottom:0;} .mx td{display:block;border-bottom:0;text-align:left;}
 .mx td .ce{flex-direction:row;align-items:center;gap:1.2mm;} .mx td .en{display:inline;font-size:var(--pt-legenda);color:var(--c-texto-pequeno);}
}
"""


def css(fmt):
    return CSS


def _mk(estado):
    return f'<svg class="mk" viewBox="0 0 10 10" role="img" aria-label="{_ROTULO[estado]}">{_ESTADO[estado]}</svg>'


def _celula(c):
    est, nota = (c.get("e"), c.get("n", "")) if isinstance(c, dict) else (c, "")
    if est not in _ESTADO:
        raise ValueError(f"estado '{est}' desconhecido (use: {', '.join(_ESTADO)})")
    return est, nota


def _valida(m):
    erros = []
    col, lin = m.get("colunas") or [], m.get("linhas") or []
    if not 2 <= len(col) <= 6:
        erros.append("matriz pede de 2 a 6 colunas")
    if not 3 <= len(lin) <= 9:
        erros.append("matriz pede de 3 a 9 linhas")
    for i, x in enumerate(lin, 1):
        if not x.get("nome"):
            erros.append(f"linha {i}: falta 'nome'")
        if len(x.get("celulas", [])) != len(col):
            erros.append(f"linha {i} ({x.get('nome')}): {len(x.get('celulas', []))} celulas para {len(col)} colunas")
        for c in x.get("celulas", []):
            try:
                _celula(c)
            except ValueError as ex:
                erros.append(f"linha {i}: {ex}")
    if erros:
        raise ValueError("conteudo invalido (matriz):\n- " + "\n- ".join(erros))


def html(doc, cfg, fmt):
    m = doc.get("matriz")
    if not m:
        raise ValueError("conteudo invalido:\n- falta 'matriz' (titulo, colunas, linhas[{nome, celulas}])")
    _valida(m)
    aj, pad = ajuste(cfg, fmt), _PADRAO[fmt]
    H, lp = aj.get("matriz_mm", pad["matriz_mm"]), aj.get("linha_pct", pad["linha_pct"])
    n = len(m["colunas"])
    cols = f'<col style="width:{lp}%">' + "".join(f'<col style="width:{(100 - lp) / n:.2f}%">' for _ in m["colunas"])
    cab = f'<th scope="col">{e(m.get("rotulo_linha", ""))}</th>' + "".join(f'<th scope="col">{e(c)}</th>' for c in m["colunas"])
    corpo = []
    for x in m["linhas"]:
        d = f'<span>{e(x["d"])}</span>' if x.get("d") else ""
        tds = []
        for k, c in enumerate(x["celulas"]):
            est, nota = _celula(c)
            nt = f"<i>{e(nota)}</i>" if nota else ""
            tds.append(f'<td><div class="ce">{_mk(est)}{nt}<span class="en">{e(m["colunas"][k])}</span></div></td>')
        corpo.append(f'<tr><th scope="row"><b>{e(x["nome"])}</b>{d}</th>{"".join(tds)}</tr>')
    pares = m.get("legenda") or [["sim", "completo"], ["parcial", "parcial"], ["nao", "vazio"]]
    lg = "".join(f'<span class="lg">{_mk(t)}{e(x)}</span>' for t, x in pares)
    leg = f'<div class="leg"><span class="lead">Marcador:</span>{lg}</div>'
    nota = f'<p class="mxn">{e(m["nota"])}</p>' if m.get("nota") else ""
    return (f'<div class="mxw">{faixa(m.get("titulo", ""), leg)}'
            f'<table class="mx" style="height:{H}mm"><colgroup>{cols}</colgroup><thead><tr>{cab}</tr></thead>'
            f'<tbody>{"".join(corpo)}</tbody></table>{nota}</div>')
