"""T2 raias: quem faz o que, em que ordem? Uma raia horizontal por ator, estacoes (etapas) em colunas,
passos como caixas e setas que cruzam as raias.

Conteudo (.json): raias{titulo, legenda[[tipo,texto]], estacoes[nome], atores[{nome, passos[{id, col, t, d?, tipo?}]}],
  setas[[de, para] ou [de, para, "aux"]]}, mais catalogo e fontes (comuns da folha).
  col = indice da estacao (0 a N-1); tipo = lê | propõe | grava (marcador); "aux" = seta tracejada de apoio.
  Seta so avanca para a direita (outra estacao) ou na mesma estacao entre raias; se cruzaria outro passo, e erro.
Config (ajuste[formato]): raias_mm = altura do desenho; raia_rotulo_mm = largura do nome do ator.
"""
from .comum import ajuste, e, faixa, legenda_faixa, marc

NOME = "raias"
PERGUNTA = "quem faz o que, em que ordem?"

_PADRAO = {"a4": {"raias_mm": 125.0, "rotulo_mm": 24.0, "folga_mm": 8.0, "cab_mm": 7.0},
           "a5": {"raias_mm": 92.0, "rotulo_mm": 18.0, "folga_mm": 5.0, "cab_mm": 7.0}}

CSS = """
.rsw{flex:0 0 auto;margin-top:var(--mm-vao-entre-blocos);}
.rs{position:relative;margin-top:2.5mm;}
.rs .est{position:absolute;top:0;display:flex;align-items:flex-end;justify-content:center;box-sizing:border-box;padding:0 1mm 1.2mm;
 font-size:var(--pt-cabecalho);line-height:1.15;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;text-align:center;color:var(--c-titulo);}
.rs .rb{position:absolute;left:0;width:100%;background:var(--c-fundo-cartao);}
.rs .ra{position:absolute;left:0;top:0;bottom:0;box-sizing:border-box;border-left:1.4mm solid var(--c-titulo);padding:1mm 1.2mm 1mm 1.8mm;
 display:flex;flex-direction:column;justify-content:center;}
.rs .ra h3{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);}
.rs .no{position:absolute;box-sizing:border-box;background:var(--c-branco);border:0.6pt solid var(--f-borda);border-top:1.4pt solid var(--c-titulo);
 border-radius:0.9mm;padding:1.1mm 1.6mm;display:flex;flex-direction:column;justify-content:center;color:var(--c-texto);}
.rs .no b{display:flex;gap:1.2mm;align-items:flex-start;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-titulo);}
.rs .no b .mk{margin-top:0.45mm;}
.rs .no span{display:block;margin-top:0.6mm;font-size:var(--pt-legenda);line-height:1.25;color:var(--c-texto-pequeno);}
.rs .no .en{display:none;font-style:normal;}
.rs .lig{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;}
.rs .lig path.s{fill:none;stroke:var(--c-titulo);stroke-width:0.26;}
.rs .lig path.x{fill:none;stroke:var(--f-linha);stroke-width:0.26;stroke-dasharray:1.2 0.9;}
.rs .lig .ah{fill:var(--c-titulo);} .rs .lig .ax{fill:var(--f-linha);}
@media screen and (max-width:700px){
 .rs{width:auto!important;height:auto!important;display:flex;flex-direction:column;gap:2mm;}
 .rs .est,.rs .lig{display:none;}
 .rs .rb{position:static!important;height:auto!important;display:flex;flex-direction:column;gap:2mm;padding:2mm;}
 .rs .ra,.rs .no{position:static!important;width:auto!important;height:auto!important;}
 .rs .no .en{display:block;font-size:var(--pt-legenda);color:var(--c-texto-pequeno);}
}
"""


def css(fmt):
    return CSS


def _largura_mm(fmt):
    import tokens
    t = tokens.carregar(fmt)
    p, m = t["pagina"]["largura_mm"], t["margens"]
    if "lado_espiral_mm" in m:
        return p - m["lado_espiral_mm"]["alvo"] - m["externa_mm"]["alvo"]
    return p - m["esquerda_mm"]["alvo"] - m["direita_mm"]["alvo"]


def _valida(r):
    erros = []
    est, atores = r.get("estacoes") or [], r.get("atores") or []
    if not (2 <= len(est) <= 6):
        erros.append("raias pede de 2 a 6 estacoes")
    if not (2 <= len(atores) <= 5):
        erros.append("raias pede de 2 a 5 atores (raias)")
    ids = {}
    for i, a in enumerate(atores):
        for p in a.get("passos", []):
            if p.get("id") in ids:
                erros.append(f"id de passo repetido: {p.get('id')}")
            if not isinstance(p.get("col"), int) or not 0 <= p["col"] < len(est):
                erros.append(f"passo {p.get('id')}: col fora de 0 a {len(est) - 1}")
            if not p.get("t"):
                erros.append(f"passo {p.get('id')}: falta 't'")
            ids[p.get("id")] = (i, p.get("col"))
    ocupado = {}
    for pid, rc in ids.items():
        if rc in ocupado:
            erros.append(f"passos {ocupado[rc]} e {pid} na mesma raia e estacao")
        ocupado[rc] = pid
    for s in r.get("setas", []):
        for k in s[:2]:
            if k not in ids:
                erros.append(f"seta aponta para id inexistente: {k}")
    if erros:
        raise ValueError("conteudo invalido (raias):\n- " + "\n- ".join(erros))
    return ids


def _rota(de, para, g, usados):
    """Caminho ortogonal (lista de pontos em mm) entre dois passos; g = geometria. Erro claro se cruzaria um passo."""
    (r1, c1), (r2, c2) = de, para
    ocupado = g["ocupado"]
    x1 = lambda c: g["x0"](c) + g["nw"]
    yc = lambda r: g["y"](r)
    if c2 < c1 or (c2 == c1 and r2 == r1):
        raise ValueError(f"seta {g['nome']}: so avanca para a direita ou muda de raia na mesma estacao")
    if c1 == c2:  # mesma estacao, outra raia: vertical entre as bordas
        lo, hi = sorted((r1, r2))
        if any((r, c1) in ocupado for r in range(lo + 1, hi)):
            raise ValueError(f"seta {g['nome']}: cruzaria um passo da estacao {c1}")
        x = g["x0"](c1) + g["nw"] / 2
        s = 1 if r2 > r1 else -1
        return [(x, yc(r1) + s * g["nh"] / 2), (x, yc(r2) - s * g["nh"] / 2)]
    xa, xb = x1(c1), g["x0"](c2)
    if r1 == r2:
        if any((r1, c) in ocupado for c in range(c1 + 1, c2)):
            raise ValueError(f"seta {g['nome']}: cruzaria um passo da raia")
        return [(xa, yc(r1)), (xb, yc(r2))]
    livre_a = not any((r1, c) in ocupado for c in range(c1 + 1, c2))
    livre_b = not any((r2, c) in ocupado for c in range(c1 + 1, c2))
    if livre_a:
        gx = xb - g["folga"] / 2   # vertical na calha antes do destino
    elif livre_b:
        gx = xa + g["folga"] / 2   # vertical na calha logo depois da origem
    else:
        raise ValueError(f"seta {g['nome']}: cruzaria um passo; mude a coluna de um passo")
    lo, hi = sorted((yc(r1), yc(r2)))
    n = sum(1 for (x, a, b, o) in usados if abs(x - gx) < 0.6 and a < hi and b > lo and o != g["nome"].split(">")[0])
    gx += min(n, 2) * 1.4 * (-1 if n % 2 else 1) if n else 0
    usados.append((round(gx, 2), lo, hi, g["nome"].split(">")[0]))
    return [(xa, yc(r1)), (gx, yc(r1)), (gx, yc(r2)), (xb, yc(r2))]


def html(doc, cfg, fmt):
    r = doc.get("raias")
    if not r:
        raise ValueError("conteudo invalido:\n- falta 'raias' (titulo, estacoes, atores, setas)")
    ids = _valida(r)
    aj, pad = ajuste(cfg, fmt), _PADRAO[fmt]
    W = _largura_mm(fmt)
    H = aj.get("raias_mm", pad["raias_mm"])
    LW, EH, folga = aj.get("rotulo_mm", pad["rotulo_mm"]), pad["cab_mm"], aj.get("folga_mm", pad["folga_mm"])
    N, M = len(r["estacoes"]), len(r["atores"])
    cw, rh = (W - LW) / N, (H - EH) / M
    nw, nh = cw - folga, rh - 4.6
    g = {"x0": lambda c: LW + c * cw + folga / 2, "y": lambda i: EH + i * rh + rh / 2, "nw": nw, "nh": nh, "folga": folga,
         "ocupado": {rc for rc in ids.values()}}
    est = "".join(f'<div class="est" style="left:{LW + c * cw:.2f}mm;width:{cw:.2f}mm;height:{EH}mm">{e(n)}</div>'
                  for c, n in enumerate(r["estacoes"]))
    bandas, pos = [], {}
    for i, a in enumerate(r["atores"]):
        nos = []
        for p in a.get("passos", []):
            pos[p["id"]] = (i, p["col"])
            ic = marc(p["tipo"]) if p.get("tipo") else ""
            d = f'<span>{e(p["d"])}</span>' if p.get("d") else ""
            nos.append(f'<div class="no" style="left:{g["x0"](p["col"]):.2f}mm;top:{(rh - 0.8 - nh) / 2:.2f}mm;width:{nw:.2f}mm;height:{nh:.2f}mm">'
                       f'<i class="en">{e(r["estacoes"][p["col"]])}</i><b>{ic}<em style="font-style:normal">{e(p["t"])}</em></b>{d}</div>')
        bandas.append(f'<div class="rb" style="top:{EH + i * rh + 0.4:.2f}mm;height:{rh - 0.8:.2f}mm">'
                      f'<div class="ra" style="width:{LW}mm"><h3>{e(a["nome"])}</h3></div>{"".join(nos)}</div>')
    usados, tracos = [], []
    for s in r.get("setas", []):
        g["nome"] = f"{s[0]}>{s[1]}"
        pts = _rota(pos[s[0]], pos[s[1]], g, usados)
        aux = len(s) > 2 and s[2] == "aux"
        d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
        tracos.append(f'<path class="{"x" if aux else "s"}" d="{d}" marker-end="url(#{"rsx" if aux else "rsh"})"/>')
    marcador = lambda i, c: (f'<marker id="{i}" markerUnits="userSpaceOnUse" markerWidth="2.2" markerHeight="2.2" refX="2.2" refY="1.1" orient="auto">'
                             f'<path class="{c}" d="M0 0 L2.2 1.1 L0 2.2 Z"/></marker>')
    svg = (f'<svg class="lig" viewBox="0 0 {W:.2f} {H:.2f}" width="{W:.2f}mm" height="{H:.2f}mm" aria-hidden="true">'
           f'<defs>{marcador("rsh", "ah")}{marcador("rsx", "ax")}</defs>{"".join(tracos)}</svg>')
    leg = legenda_faixa(r.get("legenda_titulo", "Marcador:"), r.get("legenda", [])) if r.get("legenda") else ""
    return (f'<div class="rsw">{faixa(r.get("titulo", ""), leg)}'
            f'<div class="rs" style="width:{W:.2f}mm;height:{H:.2f}mm">{est}{"".join(bandas)}{svg}</div></div>')
