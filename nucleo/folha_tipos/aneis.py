"""T6 aneis: o que protege o que, de fora para dentro? Retangulos arredondados aninhados, recuo por anel,
tom do claro (fora) ao marinho (nucleo protegido).

Conteudo (.json): aneis{titulo, sentido?, aneis[{nome, d, barra?[ate 4 textos curtos]}], nucleo{nome, d}},
  mais catalogo e fontes (comuns da folha). A lista vai do anel de fora para o de dentro; 2 a 5 aneis.
Config (ajuste[formato]): aneis_mm = altura do desenho; recuo_mm = recuo de cada anel.
"""
from .comum import ajuste, e, faixa

NOME = "aneis"
PERGUNTA = "o que protege o que, de fora para dentro?"

_PADRAO = {"a4": {"aneis_mm": 140.0, "recuo_mm": 7.0},
           "a5": {"aneis_mm": 82.0, "recuo_mm": 4.6}}

CSS = """
.anw{flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);}
.an{margin-top:2.5mm;display:flex;flex-direction:column;}
.an .rg{flex:1 1 0;min-height:0;display:flex;flex-direction:column;box-sizing:border-box;
 background:color-mix(in srgb,var(--c-titulo) var(--tom),#ffffff);border:0.6pt solid var(--f-borda);border-radius:2.4mm;
 padding:1.8mm var(--ins) var(--ins);}
.an .rh{flex:0 0 auto;display:grid;grid-template-columns:28% 1fr;column-gap:3mm;align-items:baseline;padding-bottom:1.4mm;}
.an .rh h3{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);}
.an .rh p{margin:0;font-size:var(--pt-corpo);line-height:1.3;color:var(--c-texto);}
.an .rh ul{grid-column:2;list-style:none;margin:1mm 0 0;padding:0;display:flex;flex-wrap:wrap;gap:0.8mm;}
.an .rh li{background:var(--c-branco);border:0.6pt solid var(--f-borda);border-radius:0.9mm;padding:0.2mm 1.5mm;
 font-size:var(--pt-legenda);line-height:1.25;color:var(--c-texto-pequeno);}
.an .nu{flex:1 1 0;min-height:0;box-sizing:border-box;background:var(--c-titulo);border-radius:1.6mm;padding:2mm 4mm;
 display:flex;flex-direction:column;justify-content:center;text-align:center;}
.an .nu h3{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-branco);}
.an .nu p{margin:0.6mm 0 0;font-size:var(--pt-legenda);line-height:1.3;color:var(--c-sobre-escuro-texto);}
@media screen and (max-width:700px){
 .an{height:auto!important;} .an .rg{--ins:2.5mm!important;}
 .an .rh{grid-template-columns:1fr;row-gap:0.6mm;} .an .rh ul{grid-column:1;}
}
"""


def css(fmt):
    return CSS


def _valida(a):
    erros = []
    lista = a.get("aneis") or []
    if not 2 <= len(lista) <= 5:
        erros.append("aneis pede de 2 a 5 aneis alem do nucleo")
    for i, x in enumerate(lista, 1):
        for k in ("nome", "d"):
            if not x.get(k):
                erros.append(f"anel {i}: falta '{k}'")
        if len(x.get("barra", [])) > 4:
            erros.append(f"anel {i}: no maximo 4 itens em 'barra'")
    nu = a.get("nucleo") or {}
    for k in ("nome", "d"):
        if not nu.get(k):
            erros.append(f"nucleo: falta '{k}'")
    if erros:
        raise ValueError("conteudo invalido (aneis):\n- " + "\n- ".join(erros))


def html(doc, cfg, fmt):
    a = doc.get("aneis")
    if not a:
        raise ValueError("conteudo invalido:\n- falta 'aneis' (titulo, aneis[{nome, d}], nucleo{nome, d})")
    _valida(a)
    aj, pad = ajuste(cfg, fmt), _PADRAO[fmt]
    H, ins = aj.get("aneis_mm", pad["aneis_mm"]), aj.get("recuo_mm", pad["recuo_mm"])
    nu = a["nucleo"]
    miolo = f'<div class="nu"><h3>{e(nu["nome"])}</h3><p>{e(nu["d"])}</p></div>'
    n = len(a["aneis"])
    for i in range(n - 1, -1, -1):  # de dentro para fora: o anel de fora embrulha os de dentro
        x = a["aneis"][i]
        barra = "".join(f"<li>{e(t)}</li>" for t in x.get("barra", []))
        barra = f"<ul>{barra}</ul>" if barra else ""
        tom = 7 + 20 * i / max(n - 1, 1)  # % de marinho sobre branco: 7 fora, 27 no anel de dentro
        miolo = (f'<div class="rg" style="--tom:{tom:.0f}%;--ins:{ins}mm"><div class="rh"><h3>{e(x["nome"])}</h3>'
                 f'<p>{e(x["d"])}</p>{barra}</div>{miolo}</div>')
    leg = (f'<div class="leg"><span class="lead">Leitura:</span><span>{e(a.get("sentido", "de fora para dentro"))}</span></div>')
    return (f'<div class="anw">{faixa(a.get("titulo", ""), leg)}<div class="an" style="height:{H}mm">{miolo}</div></div>')
