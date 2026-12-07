"""T5 camadas: o que depende do que? Pilha vertical de camadas, seta para baixo entre elas (cada camada
depende da de baixo) e, a direita, a decisao tomada em cada camada.

Conteudo (.json): camadas{titulo, legenda_texto?, rotulo_camada?, rotulo_decisao?,
  camadas[{nome, d, decisao, itens?[ate 5 textos curtos]}]}, mais catalogo e fontes (comuns da folha).
  A ordem da lista e de cima (quem usa) para baixo (quem sustenta); 2 a 6 camadas.
Config (ajuste[formato]): camadas_mm = altura do desenho; decisao_pct = largura da coluna da decisao.
"""
from .comum import ajuste, e, faixa

NOME = "camadas"
PERGUNTA = "o que depende do que?"

_PADRAO = {"a4": {"camadas_mm": 134.0, "decisao_pct": 40.0},
           "a5": {"camadas_mm": 84.0, "decisao_pct": 42.0}}

CSS = """
.cmw{flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);}
.cm{display:flex;flex-direction:column;margin-top:2.5mm;}
.cm .cmh,.cm .cml,.cm .cma{display:grid;grid-template-columns:calc(100% - var(--dec)) var(--dec);}
.cm .cmh{flex:0 0 auto;height:6mm;align-items:flex-end;padding-bottom:1.2mm;font-size:var(--pt-cabecalho);line-height:1.15;font-weight:700;
 letter-spacing:0.06em;text-transform:uppercase;color:var(--c-titulo);}
.cm .cmh span:last-child{padding-left:5mm;}
.cm .cml{flex:1 1 0;min-height:0;}
.cm .cmc{box-sizing:border-box;background:var(--c-fundo-cartao);border-left:1.4mm solid var(--c-titulo);padding:1.6mm 3mm;
 display:flex;flex-direction:column;justify-content:center;}
.cm .cmc h3{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);}
.cm .cmc p{margin:0.6mm 0 0;font-size:var(--pt-corpo);line-height:1.3;color:var(--c-texto);}
.cm .cmc ul{list-style:none;margin:1.4mm 0 0;padding:0;display:flex;flex-wrap:wrap;gap:1mm;}
.cm .cmc li{background:var(--c-branco);border:0.6pt solid var(--f-borda);border-radius:0.9mm;padding:0.3mm 1.6mm;
 font-size:var(--pt-legenda);line-height:1.25;color:var(--c-texto-pequeno);}
.cm .cmd{box-sizing:border-box;margin-left:5mm;padding-left:3mm;border-left:0.6pt solid var(--f-linha);display:flex;flex-direction:column;justify-content:center;}
.cm .cmd b{display:block;font-size:var(--pt-cartao-titulo);line-height:1.25;font-weight:700;color:var(--c-destaque);}
.cm .cmd span{display:block;margin-top:0.6mm;font-size:var(--pt-legenda);line-height:1.3;color:var(--c-texto-pequeno);}
.cm .cma{flex:0 0 5mm;}
.cm .cma svg{grid-column:1;justify-self:center;align-self:center;width:3.4mm;height:4.4mm;}
.cm .cma path.l{fill:none;stroke:var(--c-titulo);stroke-width:1.2;}
.cm .cma path.h{fill:var(--c-titulo);}
@media screen and (max-width:700px){
 .cm{height:auto!important;}
 .cm .cmh{display:none;}
 .cm .cml{display:flex;flex-direction:column;}
 .cm .cma{display:flex;justify-content:center;}
 .cm .cmd{margin:1.5mm 0 0;padding-left:2mm;border-left:1.4pt solid var(--c-destaque);}
}
"""

_SETA = ('<svg viewBox="0 0 10 13" aria-hidden="true"><path class="l" d="M5 0 V8.6"/><path class="h" d="M1.2 7.6 L5 12.6 L8.8 7.6 Z"/></svg>')


CSS_A5 = """
.f-a5 .cm .cmc{padding:1mm 2.4mm;} .f-a5 .cm .cmc p{margin-top:0.3mm;line-height:1.25;} .f-a5 .cm .cmc ul{margin-top:1mm;}
.f-a5 .cm .cmd{margin-left:3mm;padding-left:2.4mm;}
.f-a5 .cm .cma{flex-basis:3.8mm;} .f-a5 .cm .cma svg{height:3.4mm;width:2.8mm;}
"""


def css(fmt):
    return CSS + (CSS_A5 if fmt == "a5" else "")


def _valida(c):
    erros = []
    lista = c.get("camadas") or []
    if not 2 <= len(lista) <= 6:
        erros.append("camadas pede de 2 a 6 camadas")
    for i, x in enumerate(lista, 1):
        for k in ("nome", "d", "decisao"):
            if not x.get(k):
                erros.append(f"camada {i}: falta '{k}'")
        if len(x.get("itens", [])) > 5:
            erros.append(f"camada {i}: no maximo 5 itens")
    if erros:
        raise ValueError("conteudo invalido (camadas):\n- " + "\n- ".join(erros))


def html(doc, cfg, fmt):
    c = doc.get("camadas")
    if not c:
        raise ValueError("conteudo invalido:\n- falta 'camadas' (titulo, camadas[{nome, d, decisao}])")
    _valida(c)
    aj, pad = ajuste(cfg, fmt), _PADRAO[fmt]
    H, dec = aj.get("camadas_mm", pad["camadas_mm"]), aj.get("decisao_pct", pad["decisao_pct"])
    linhas = []
    for i, x in enumerate(c["camadas"]):
        itens = "".join(f"<li>{e(t)}</li>" for t in x.get("itens", []))
        itens = f"<ul>{itens}</ul>" if itens else ""
        linhas.append(f'<div class="cml"><div class="cmc"><h3>{e(x["nome"])}</h3><p>{e(x["d"])}</p>{itens}</div>'
                      f'<div class="cmd"><b>{e(x["decisao"])}</b>{"<span>" + e(x["decisao_d"]) + "</span>" if x.get("decisao_d") else ""}</div></div>')
        if i < len(c["camadas"]) - 1:
            linhas.append(f'<div class="cma">{_SETA}</div>')
    leg = (f'<div class="leg"><span class="lead">Seta:</span><span>{e(c.get("legenda_texto", "depende da camada de baixo"))}</span></div>')
    cab = f'<div class="cmh"><span>{e(c.get("rotulo_camada", "Camada"))}</span><span>{e(c.get("rotulo_decisao", "Decisão"))}</span></div>'
    return (f'<div class="cmw">{faixa(c.get("titulo", ""), leg)}'
            f'<div class="cm" style="height:{H}mm;--dec:{dec}%">{cab}{"".join(linhas)}</div></div>')
