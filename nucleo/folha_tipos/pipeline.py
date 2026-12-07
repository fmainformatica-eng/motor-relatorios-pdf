"""T3 pipeline com portoes: em que ordem e o que barra? Etapas em linha, uma trilha por caminho; entre as etapas, um
portao (barra cheia = bloqueia, barra vazada = so comenta) com a condicao escrita na etapa que o guarda.

Conteudo (.json): pipeline{titulo, legenda_titulo?, legenda[[barra|comenta, texto]],
  trilhas[{nome, entra?, sai?, etapas[{t, d?, portao?{tipo: barra|comenta, t}}]}]}, mais catalogo e fontes (comuns da folha).
  portao de uma etapa fica na saida dela, antes da proxima; na ultima etapa vale como portao de saida.
  De 1 a 3 trilhas, de 3 a 5 etapas por trilha (mais que isso nao cabe legivel em A5).
Config (ajuste[formato]): pipeline_mm = altura do desenho (as trilhas dividem essa altura).
"""
from .comum import ajuste, e, faixa

NOME = "pipeline"
PERGUNTA = "em que ordem e o que barra?"

_PADRAO = {"a4": {"pipeline_mm": 112.0}, "a5": {"pipeline_mm": 92.0}}
_TIPOS = {"barra": "gb", "comenta": "gc"}

CSS = """
.pl{flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);display:flex;flex-direction:column;}
.pl .gb,.pl .gc,.leg .gb,.leg .gc{display:inline-block;flex:none;box-sizing:border-box;width:1.2mm;height:3mm;border:0.5pt solid var(--c-titulo);}
.pl .gb,.leg .gb{background:var(--c-titulo);} .pl .gc,.leg .gc{background:var(--c-branco);}
.pl .corpo{flex:1 1 0;min-height:0;display:flex;flex-direction:column;gap:3mm;margin-top:2.5mm;}
.pl .tr{flex:1 1 0;min-height:0;display:flex;flex-direction:column;gap:1.2mm;}
.pl .tn{display:flex;justify-content:space-between;gap:3mm;align-items:baseline;font-size:var(--pt-cabecalho);line-height:1.2;
 font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:var(--c-titulo);}
.pl .tn span{font-weight:600;letter-spacing:0;text-transform:none;font-size:var(--pt-legenda);color:var(--c-texto-pequeno);}
.pl .fio{flex:1 1 0;min-height:0;display:grid;align-items:stretch;}
.pl .et{box-sizing:border-box;min-width:0;background:var(--c-fundo-cartao);border:0.6pt solid var(--f-borda);border-top:1.4pt solid var(--c-titulo);
 border-radius:0.9mm;padding:1.8mm 2mm;display:flex;flex-direction:column;color:var(--c-texto);}
.pl .et .n{font-size:var(--pt-cabecalho);line-height:1;font-weight:700;color:var(--c-destaque);margin-bottom:0.8mm;}
.pl .et h3{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);overflow-wrap:anywhere;}
.pl .et p{margin:0.8mm 0 0;font-size:var(--pt-legenda);line-height:1.28;color:var(--c-texto-pequeno);overflow-wrap:anywhere;}
.pl .et .pq{margin-top:auto;padding-top:1.4mm;display:flex;gap:1.3mm;align-items:flex-start;font-size:var(--pt-legenda);line-height:1.25;
 color:var(--c-texto);overflow-wrap:anywhere;}
.pl .et .pq i{margin-top:0.2mm;}
.pl .gt{position:relative;display:flex;justify-content:center;align-items:stretch;}
.pl .gt::before{content:"";position:absolute;left:0;right:0.5mm;top:50%;border-top:0.35mm solid var(--f-linha);}
.pl .gt::after{content:"";position:absolute;right:0;top:50%;margin-top:-0.9mm;border-left:1.5mm solid var(--f-linha);border-top:0.9mm solid transparent;border-bottom:0.9mm solid transparent;}
.pl .gt i{position:relative;z-index:1;width:1.2mm;height:auto;}
@media screen and (max-width:700px){
 .pl{height:auto!important;}
 .pl .corpo{gap:4mm;}
 .pl .fio{display:flex!important;flex-direction:column;gap:0;}
 .pl .gt{height:7mm;} .pl .gt::before{left:50%;right:auto;top:0;bottom:0.9mm;border-top:0;border-left:0.35mm solid var(--f-linha);}
 .pl .gt::after{left:50%;right:auto;top:auto;bottom:0;margin:0 0 0 -0.9mm;border-left:0.9mm solid transparent;border-right:0.9mm solid transparent;border-top:1.5mm solid var(--f-linha);border-bottom:0;}
 .pl .gt i{width:7mm;height:1.2mm;}
}
"""


def css(fmt):
    return CSS


def _valida(p):
    erros = []
    tr = p.get("trilhas") or []
    if not 1 <= len(tr) <= 3:
        erros.append("pipeline pede de 1 a 3 trilhas")
    for i, t in enumerate(tr):
        n = len(t.get("etapas") or [])
        if not 3 <= n <= 5:
            erros.append(f"trilha {i + 1}: pede de 3 a 5 etapas (tem {n})")
        for j, et in enumerate(t.get("etapas") or []):
            if not et.get("t"):
                erros.append(f"trilha {i + 1}, etapa {j + 1}: falta 't'")
            pq = et.get("portao")
            if pq and (pq.get("tipo") not in _TIPOS or not pq.get("t")):
                erros.append(f"trilha {i + 1}, etapa {j + 1}: portao pede tipo ({'|'.join(_TIPOS)}) e 't'")
    for par in p.get("legenda") or []:
        if par[0] not in _TIPOS:
            erros.append(f"legenda: tipo '{par[0]}' desconhecido (use {'|'.join(_TIPOS)})")
    if erros:
        raise ValueError("conteudo invalido (pipeline):\n- " + "\n- ".join(erros))


def _legenda(p):
    pares = p.get("legenda") or []
    if not pares:
        return ""
    itens = "".join(f'<span class="lg"><i class="{_TIPOS[t]}"></i>{e(x)}</span>' for t, x in pares if x)
    return f'<div class="leg"><span class="lead">{e(p.get("legenda_titulo", "Portão:"))}</span>{itens}</div>'


def _trilha(t):
    et = t["etapas"]
    n = len(et)
    pecas = ['<div class="gt"></div>']  # seta de entrada
    for j, x in enumerate(et):
        pq = x.get("portao")
        d = f'<p>{e(x["d"])}</p>' if x.get("d") else ""
        gate = (f'<div class="pq"><i class="{_TIPOS[pq["tipo"]]}"></i><span>{e(pq["t"])}</span></div>') if pq else ""
        pecas.append(f'<div class="et"><span class="n">{j + 1}</span><h3>{e(x["t"])}</h3>{d}{gate}</div>')
        barra = f'<i class="{_TIPOS[pq["tipo"]]}"></i>' if pq else ""
        pecas.append(f'<div class="gt">{barra}</div>')  # portao entre etapas; na ultima, seta de saida
    grade = ["3.5mm"] + ["minmax(0,1fr) 5mm"] * (n - 1) + ["minmax(0,1fr)", "3.5mm"]
    ee = " · ".join(f"{r}: {e(t[k])}" for k, r in (("entra", "Entra"), ("sai", "Sai")) if t.get(k))
    nome = f'<div class="tn">{e(t.get("nome", ""))}<span>{ee}</span></div>'
    return f'<div class="tr">{nome}<div class="fio" style="grid-template-columns:{" ".join(grade)}">{"".join(pecas)}</div></div>'


def html(doc, cfg, fmt):
    p = doc.get("pipeline")
    if not p:
        raise ValueError("conteudo invalido:\n- falta 'pipeline' (titulo, trilhas)")
    _valida(p)
    H = ajuste(cfg, fmt).get("pipeline_mm", _PADRAO[fmt]["pipeline_mm"])
    corpo = "".join(_trilha(t) for t in p["trilhas"])
    return f'<div class="pl" style="height:{H}mm">{faixa(p.get("titulo", ""), _legenda(p))}<div class="corpo">{corpo}</div></div>'
