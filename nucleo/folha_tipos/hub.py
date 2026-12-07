"""T1 hub e raios: o que compoe isto? Centro ligado a 7 cartoes (3 a esquerda, 3 a direita, 1 embaixo).

Conteudo (.json ou .md `chave | texto | fonte`): centro{nome,linha,imagem?}, cartoes[{t,n,l,p}] x7.
Config (ajuste[formato]): hub_mm = altura do desenho (cartoes ~31% dela).
"""
import re
from pathlib import Path

from .comum import ajuste, e

NOME = "hub"
PERGUNTA = "o que compoe isto?"

ICONE = ('<svg viewBox="0 0 24 24" width="100%" height="100%" aria-hidden="true"><rect width="24" height="24" fill="#fff"/>'
         '<circle cx="12" cy="12" r="6" fill="none" stroke="#153d63" stroke-width="1.6"/>'
         '<path d="M8.8 12.2 L11 14.4 L15.4 9.8" fill="none" stroke="#156082" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')

CSS = """
.hub{position:relative;flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);}
.hub .lin{position:absolute;left:0;top:0;width:100%;height:100%;}
.hub .lin line{stroke:var(--f-linha);stroke-width:1px;}
.cp{position:absolute;background:var(--c-fundo-cartao);border:0.6pt solid var(--f-borda);border-top:1.4pt solid var(--c-titulo);
 border-radius:0.9mm;padding:2mm 3mm;display:flex;flex-direction:column;justify-content:center;color:var(--c-texto);}
.cp h2{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);}
.cp .nl{display:flex;align-items:center;gap:2.2mm;margin-top:0.8mm;}
.cp .num{font-size:var(--pt-numero-grande);line-height:1;font-weight:700;color:var(--c-destaque);letter-spacing:-0.02em;white-space:nowrap;}
.cp .leg{font-size:var(--pt-legenda);line-height:1.25;color:var(--c-texto-pequeno);}
.cp p{margin:1mm 0 0;font-size:var(--pt-corpo);line-height:1.3;color:var(--c-texto);}
.foto{position:absolute;border-radius:50%;overflow:hidden;border:1.4mm solid var(--c-titulo);background:#fff;}
.foto img{width:100%;height:100%;object-fit:cover;display:block;}
.nome{position:absolute;text-align:center;display:flex;flex-direction:column;justify-content:flex-end;}
.nome b{display:block;font-size:14pt;line-height:1.1;color:var(--c-titulo);}
.nome span{display:block;font-size:var(--pt-cartao-titulo);font-weight:600;line-height:1.3;color:var(--c-destaque);margin-top:0.8mm;}
"""
CSS_A5 = """
.f-a5 .cp{display:grid;grid-template-columns:auto 1fr;column-gap:2.2mm;align-content:center;padding:1.6mm 2.6mm;}
.f-a5 .cp .nl{display:contents;}
.f-a5 .cp h2{grid-column:2;grid-row:1;align-self:end;}
.f-a5 .cp .num{grid-column:1;grid-row:1/3;align-self:center;}
.f-a5 .cp .leg{grid-column:2;grid-row:2;align-self:start;}
.f-a5 .cp p{grid-column:1/3;margin-top:1.2mm;line-height:1.25;}
"""
CSS_TELA = """
 .hub{height:auto!important;min-height:0;display:flex;flex-direction:column;gap:3mm;}
 .hub .lin{display:none;}
 .cp,.nome{position:static!important;width:auto!important;height:auto!important;}
 .foto{position:static!important;order:-1;width:22mm!important;height:22mm!important;margin:0 auto;}
 .nome{order:-1;}
"""


def css(fmt):
    """CSS completo do tipo (inclui a regra de celular em @media)."""
    return CSS + (CSS_A5 if fmt == "a5" else "") + "@media screen and (max-width:700px){" + CSS_TELA + "}"


def le_md(arq):
    """CONTEUDO.md (`chave | texto | fonte`) -> dict normalizado. Linhas antes do primeiro `## ` sao ignoradas;
    chave repetida e erro; `area | nome` abre uma area e `fer | nome | o que faz | tipo` entra nela."""
    c, modo, areas = {}, False, []
    for l in Path(arq).read_text(encoding="utf-8").splitlines():
        if l.startswith("## "):
            modo = True
            continue
        m = re.match(r"^(\w+) \| (.*?)(?: \| (.*))?$", l)
        if not (modo and m):
            continue
        if m.group(1) == "area":
            areas.append({"nome": m.group(2), "itens": []})
        elif m.group(1) == "fer":
            n, d, t = [x.strip() for x in l[len("fer | "):].split(" | ")[:3]]
            areas[-1]["itens"].append([n, d, t])
        else:
            assert m.group(1) not in c, f"chave repetida: {m.group(1)}"
            c[m.group(1)] = m.group(2)
    falta = [k for k in ("secao", "topo", "folha", "manchete", "c_nome", "c_linha", "fontes") if k not in c]
    falta += [f"c{i}_{x}" for i in range(1, 8) for x in "tnlp" if f"c{i}_{x}" not in c]
    if falta:
        raise ValueError("CONTEUDO.md sem as chaves: " + ", ".join(falta))
    return {
        "secao": c["secao"], "topo": c["topo"], "folha": c["folha"], "manchete": c["manchete"],
        "centro": {"nome": c["c_nome"], "linha": c["c_linha"]},
        "cartoes": [{x: c[f"c{i}_{x}"] for x in "tnlp"} for i in range(1, 8)],
        "catalogo": {"titulo": c.get("fer_t", ""), "legenda_titulo": c.get("leg_t", "Marcador:"), "legenda": [["lê", c.get("leg_le", "")], ["grava", c.get("leg_gr", "")]],
                     "areas": areas},
        "fontes": c["fontes"],
    }


def cartao(c, estilo):
    return (f'<div class="cp" style="{estilo}"><h2>{e(c["t"])}</h2>'
            f'<div class="nl"><div class="num">{e(c["n"])}</div><div class="leg">{e(c["l"])}</div></div>'
            f'<p>{e(c["p"])}</p></div>')


def html(doc, cfg, fmt):
    """Centro ligado a 7 cartoes. Tudo em % da altura/largura do hub, para a linha (SVG em %) tocar a borda real
    do cartao: AL = altura do cartao, GP = vao entre linhas."""
    if len(doc.get("cartoes", [])) != 7 or not doc.get("centro"):
        raise ValueError("conteudo invalido:\n- o hub (T1) pede 'centro' e exatamente 7 cartoes")
    c = doc["cartoes"]
    AL, GP, CW, cy = 30.5, 3.75, 33, 31.0  # % da altura (AL, GP, cy) e da largura (CW) do hub
    pos = [(0, i) for i in range(3)] + [(100 - CW, i) for i in range(3)] + [(35, 2)]
    cards, linhas = [], []
    for k, (x, linha) in enumerate(pos):
        top = linha * (AL + GP)
        larg = 30 if k == 6 else CW
        cards.append(cartao(c[k], f"left:{x}%;top:{top:g}%;width:{larg}%;height:{AL}%"))
        if k == 6:
            ax, ay = 50, top                      # topo do cartao de baixo
        else:
            ax = CW if k < 3 else 100 - CW        # borda interna do cartao
            ay = top + AL / 2 if linha < 2 else top + 2.5  # linha de baixo sobe pelo canto, sem cruzar o do meio
        linhas.append(f'<line x1="{ax:g}%" y1="{ay:g}%" x2="50%" y2="{cy:g}%"/>')
    cen = doc["centro"]
    interior = f'<img src="{e(cen["imagem"])}" alt="">' if cen.get("imagem") else ICONE
    R = "var(--R)"
    h = ajuste(cfg, fmt).get("hub_mm", 150 if fmt == "a4" else 100)
    r = 12 if fmt == "a4" else 10.5
    return (f'<div class="hub" style="height:{h}mm;--R:{r}mm"><svg class="lin" width="100%" height="100%" aria-hidden="true">{"".join(linhas)}</svg>'
            f'<div class="nome" style="left:calc({CW}% + 2mm);width:calc({100 - 2 * CW}% - 4mm);top:calc({cy}% - {R} - 13mm);height:11.5mm">'
            f'<b>{e(cen["nome"])}</b><span>{e(cen["linha"])}</span></div>'
            f'<div class="foto" style="left:calc(50% - {R});top:calc({cy}% - {R});width:calc(2*{R});height:calc(2*{R})">{interior}</div>'
            f'{"".join(cards)}</div>')
