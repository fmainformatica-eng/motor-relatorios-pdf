"""Tokens do design system PDF Lumina viram CSS. Fonte unica dos numeros: o design system.

carregar(formato) -> dict   base.json + a4.json|a5.json (aplica escala_override do A5)
css(formato, ajuste=None) -> str   CSS pronto para embutir em <style>
"""
import json
from pathlib import Path

DS = Path("C:/Users/felipe.azevedo/.claude/skills/design-system-pdf-lumina/tokens")
FONTES = Path(__file__).resolve().parent / "fontes"
PESOS = (("OpenSans-Regular.ttf", 400), ("OpenSans-SemiBold.ttf", 600), ("OpenSans-Bold.ttf", 700))


def _ler(nome):
    return json.loads((DS / f"{nome}.json").read_text(encoding="utf-8"))


def carregar(formato):
    formato = formato.lower()
    if formato not in ("a4", "a5"):
        raise ValueError("formato deve ser 'a4' ou 'a5'")
    t = _ler("base")
    f = _ler(formato)
    for k, v in f.items():
        if k not in t:
            t[k] = v
    for nome, ov in (f.get("escala_override") or {}).items():
        if nome.startswith("_") or not isinstance(ov, dict):
            continue
        t["escala"].setdefault(nome, {}).update(ov)
    t["formato"] = formato
    return t


def _n(x):
    return f"{x:.4g}"


def _margens(t):
    m = t["margens"]
    v = lambda k: m[k]["alvo"]
    if t["formato"] == "a4":
        return {"a4": (v("topo_mm"), v("direita_mm"), v("rodape_mm"), v("esquerda_mm"))}
    e, x, top, pe = v("lado_espiral_mm"), v("externa_mm"), v("topo_mm"), v("pe_mm")
    return {"right": (top, x, pe, e), "left": (top, e, pe, x)}  # pagina impar e :right


def corpo_pt(t, ajuste=None):
    return valor_pt(t, "corpo", ajuste)


def valor_pt(t, chave, ajuste=None):
    e = t["escala"][chave]
    v = e["alvo"]
    if ajuste and chave in ajuste:
        v = min(max(float(ajuste[chave]), e.get("min", e["alvo"])), e.get("max", e["alvo"]))
    return v


def css(formato, ajuste=None):
    t = carregar(formato)
    c = {k: v["hex"] for k, v in t["cores"].items() if isinstance(v, dict) and "hex" in v}
    out = []
    for arq, peso in PESOS:
        uri = (FONTES / arq).resolve().as_uri()
        out.append(f"@font-face{{font-family:'Open Sans';font-weight:{peso};font-style:normal;src:url('{uri}') format('truetype');}}")
    w, h = t["pagina"]["largura_mm"], t["pagina"]["altura_mm"]
    for sel, (top, dir_, pe, esq) in _margens(t).items():
        sel = "" if sel == "a4" else f" :{sel}"
        out.append(f"@page{sel}{{size:{_n(w)}mm {_n(h)}mm;margin:{_n(top)}mm {_n(dir_)}mm {_n(pe)}mm {_n(esq)}mm;}}")

    var = [f"--c-{k.replace('_', '-')}:{v};" for k, v in c.items()]
    esc = {}
    for k, e in t["escala"].items():
        if k.startswith("_"):
            continue
        esc[k] = valor_pt(t, k, ajuste)
        var.append(f"--pt-{k.replace('_', '-')}:{_n(esc[k])}pt;")
        if "entrelinha" in e:
            var.append(f"--ent-{k.replace('_', '-')}:{_n(e['entrelinha'])};")
    for k, e in t["espacos"].items():
        if k.startswith("_"):
            continue
        if k.endswith("_pt"):
            var.append(f"--pt-{k[:-3].replace('_', '-')}:{_n(e['alvo'])}pt;")
        else:
            var.append(f"--mm-{k.replace('_', '-')}:{_n(e['alvo'])}mm;")
    out.append(":root{" + "".join(var) + "}")

    corpo = esc["corpo"]
    cor_corpo = "var(--c-texto)" if corpo >= 9 else "var(--c-texto-pequeno)"  # abaixo de 9 pt so #4d4d4d
    out.append(
        "*{box-sizing:border-box;}"
        "html{-webkit-print-color-adjust:exact;print-color-adjust:exact;}"
        "body{margin:0;font-family:'Open Sans';font-weight:400;font-style:normal;"
        f"font-size:var(--pt-corpo);line-height:var(--ent-corpo);color:{cor_corpo};"
        "font-variant-numeric:lining-nums;font-kerning:normal;font-synthesis:none;orphans:2;widows:2;}"
        "h1{margin:0 0 var(--mm-vao-entre-blocos);font-size:var(--pt-manchete);line-height:var(--ent-manchete);"
        "font-weight:700;color:var(--c-titulo);text-wrap:balance;break-after:avoid;}"
        "h2{margin:var(--mm-vao-entre-blocos) 0 var(--mm-paragrafo-abaixo);font-size:var(--pt-fecho);"
        "line-height:var(--ent-fecho);font-weight:700;color:var(--c-titulo);text-wrap:balance;break-after:avoid;}"
        "p{margin:0 0 var(--mm-paragrafo-abaixo);orphans:2;widows:2;}"
        "small,figcaption{font-size:var(--pt-legenda);line-height:var(--ent-legenda);color:var(--c-texto-pequeno);}"
        "sup{font-size:7.5pt;line-height:0;vertical-align:baseline;position:relative;top:-0.45em;}"
        "table{border-collapse:collapse;width:100%;}"
        "th,td{font-size:var(--pt-corpo);line-height:var(--ent-corpo);text-align:left;vertical-align:top;}"
        "tr{break-inside:avoid;}"
    )
    return "\n".join(out)
