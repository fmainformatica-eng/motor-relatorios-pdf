"""T4 mapa de zonas: onde mora cada coisa? Zonas lado a lado (fronteira fisica ou de rede), subzonas aninhadas dentro delas
e os itens que moram em cada uma. Borda cheia = zona nossa; tracejada = zona de fora.

Conteudo (.json): zonas{titulo, legenda_titulo?, legenda[[dentro|fora, texto]],
  zonas[{nome, nota?, fora?, peso?, itens?[{t, d?}], dentro?[{nome, nota?, fora?, itens[{t, d?}]}]}]}, mais catalogo e fontes.
  De 2 a 4 zonas na raiz, ate 4 subzonas por zona (um nivel de aninhamento), ate 6 itens por zona ou subzona.
  peso = largura relativa da zona (padrao 1).
Config (ajuste[formato]): zonas_mm = altura do desenho.
"""
from .comum import ajuste, e, faixa

NOME = "zonas"
PERGUNTA = "onde mora?"

_PADRAO = {"a4": {"zonas_mm": 110.0}, "a5": {"zonas_mm": 90.0}}
_TIPOS = {"dentro": "zd", "fora": "zf"}

CSS = """
.zn{flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);display:flex;flex-direction:column;}
.zn .zd,.zn .zf,.leg .zd,.leg .zf{display:inline-block;flex:none;box-sizing:border-box;width:4.2mm;height:2.8mm;border-radius:0.6mm;border:0.35mm solid var(--c-titulo);background:var(--c-fundo-cartao);}
.zn .zf,.leg .zf{border:0.35mm dashed var(--f-linha);background:var(--c-branco);}
.zn .raiz{flex:1 1 0;min-height:0;display:grid;gap:3mm;margin-top:2.5mm;}
.zn .z{box-sizing:border-box;min-width:0;display:flex;flex-direction:column;gap:2mm;padding:2mm 2.2mm;border:0.35mm solid var(--c-titulo);
 border-radius:1.2mm;background:var(--c-fundo-cartao);color:var(--c-texto);}
.zn .z.fora{border:0.35mm dashed var(--f-linha);background:var(--c-branco);}
.zn .zc{padding-bottom:1.2mm;border-bottom:0.5pt solid var(--f-borda);}
.zn .z h3{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);overflow-wrap:anywhere;}
.zn .z h4{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-destaque);overflow-wrap:anywhere;}
.zn .nt{display:block;margin-top:0.5mm;font-size:var(--pt-cabecalho);line-height:1.2;font-weight:700;letter-spacing:0.05em;text-transform:uppercase;color:var(--c-texto-pequeno);}
.zn .it{display:flex;flex-direction:column;gap:1.2mm;}
.zn .i{box-sizing:border-box;background:var(--c-branco);border:0.6pt solid var(--f-borda);border-left:1.4mm solid var(--c-titulo);border-radius:0.7mm;padding:1mm 1.8mm;}
.zn .i b{display:block;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);overflow-wrap:anywhere;}
.zn .i span{display:block;margin-top:0.4mm;font-size:var(--pt-legenda);line-height:1.25;color:var(--c-texto-pequeno);overflow-wrap:anywhere;}
.zn .sub{flex:1 1 0;display:flex;flex-direction:column;gap:2mm;}
.zn .sz{flex:1 1 auto;box-sizing:border-box;display:flex;flex-direction:column;gap:1.4mm;padding:1.6mm 1.8mm;border:0.35mm solid var(--f-borda);border-radius:1mm;background:var(--c-fundo);}
.zn .sz.fora{border:0.35mm dashed var(--f-linha);background:var(--c-branco);}
@media screen and (max-width:700px){
 .zn{height:auto!important;}
 .zn .raiz{display:flex!important;flex-direction:column;gap:3mm;}
}
"""


def css(fmt):
    return CSS


def _itens(lista, ctx):
    if len(lista) > 6:
        raise ValueError(f"conteudo invalido (zonas):\n- {ctx}: no maximo 6 itens (tem {len(lista)})")
    for i in lista:
        if not i.get("t"):
            raise ValueError(f"conteudo invalido (zonas):\n- {ctx}: item sem 't'")
    return "".join(f'<div class="i"><b>{e(i["t"])}</b>' + (f'<span>{e(i["d"])}</span>' if i.get("d") else "") + "</div>" for i in lista)


def _cab(tag, z):
    nt = f'<span class="nt">{e(z["nota"])}</span>' if z.get("nota") else ""
    return f'<div class="zc"><{tag}>{e(z["nome"])}</{tag}>{nt}</div>'


def _zona(z):
    if not z.get("nome"):
        raise ValueError("conteudo invalido (zonas):\n- zona sem 'nome'")
    ctx = f"zona '{z['nome']}'"
    corpo = ""
    if z.get("itens"):
        corpo += f'<div class="it">{_itens(z["itens"], ctx)}</div>'
    sub = z.get("dentro") or []
    if len(sub) > 4:
        raise ValueError(f"conteudo invalido (zonas):\n- {ctx}: no maximo 4 subzonas (tem {len(sub)})")
    if sub:
        sz = ""
        for s in sub:
            if not s.get("nome"):
                raise ValueError(f"conteudo invalido (zonas):\n- {ctx}: subzona sem 'nome'")
            if s.get("dentro"):
                raise ValueError(f"conteudo invalido (zonas):\n- {ctx}: so um nivel de aninhamento")
            sz += (f'<div class="sz{" fora" if s.get("fora") else ""}">{_cab("h4", s)}'
                   f'<div class="it">{_itens(s.get("itens") or [], ctx + " > " + s["nome"])}</div></div>')
        corpo += f'<div class="sub">{sz}</div>'
    if not corpo:
        raise ValueError(f"conteudo invalido (zonas):\n- {ctx}: sem itens nem subzonas")
    return f'<div class="z{" fora" if z.get("fora") else ""}">{_cab("h3", z)}{corpo}</div>'


def _legenda(p):
    pares = p.get("legenda") or []
    for t, _ in pares:
        if t not in _TIPOS:
            raise ValueError(f"conteudo invalido (zonas):\n- legenda: tipo '{t}' desconhecido (use {'|'.join(_TIPOS)})")
    if not pares:
        return ""
    itens = "".join(f'<span class="lg"><i class="{_TIPOS[t]}"></i>{e(x)}</span>' for t, x in pares if x)
    return f'<div class="leg"><span class="lead">{e(p.get("legenda_titulo", "Borda:"))}</span>{itens}</div>'


def html(doc, cfg, fmt):
    p = doc.get("zonas")
    if not p:
        raise ValueError("conteudo invalido:\n- falta 'zonas' (titulo, zonas)")
    zs = p.get("zonas") or []
    if not 2 <= len(zs) <= 4:
        raise ValueError(f"conteudo invalido (zonas):\n- pede de 2 a 4 zonas na raiz (tem {len(zs)})")
    H = ajuste(cfg, fmt).get("zonas_mm", _PADRAO[fmt]["zonas_mm"])
    cols = " ".join(f"minmax(0,{z.get('peso', 1)}fr)" for z in zs)
    return (f'<div class="zn" style="height:{H}mm">{faixa(p.get("titulo", ""), _legenda(p))}'
            f'<div class="raiz" style="grid-template-columns:{cols}">{"".join(_zona(z) for z in zs)}</div></div>')
