"""Rosca (donut): partes de um todo, com legenda numerada e valores (relatorio de oportunidade ABRALOG, MAPA-figuras R1).

Regra de uma cor para o dado: no maximo UMA fatia em destaque (marinho dos tokens); o resto em tons de cinza do texto
pequeno ou, com tom_resto="marinho", em tons de marinho com o destaque em petroleo. Numero em cada fatia e na legenda,
valor e percentual ao lado, filete fino entre linhas, sem caixa. Use de 2 a 8 partes; mais que isso pede barras.
"""
import math

from . import Tela, casas_de, css_base, esc, exigir_itens, exigir_numero, exigir_texto, num, txt, tw, _n

NOME = "rosca"
PERGUNTA = "De que e feito o todo?"
DADO = "partes de um todo (2 a 8): rotulo e valor, uma parte opcional em destaque; centro e nota opcionais"
EXEMPLO = {
    "itens": [
        {"rotulo": "Operação própria", "valor": 22, "destaque": True},
        {"rotulo": "Parceiros regionais", "valor": 18},
        {"rotulo": "Franquias", "valor": 11},
        {"rotulo": "Atacado", "valor": 9},
        {"rotulo": "Varejo online", "valor": 8},
    ],
    "centro": "de 68",
    "nota": "Dados de exemplo, fictícios.",
}
MAX_PARTES = 8
TONS = (0.62, 0.36, 0.5, 0.24, 0.42, 0.17, 0.3)   # opacidade do resto, alternada para vizinhas diferirem
R_MARCA = 2.5                                      # raio do circulo numerado sobre a fatia (mm)


def css(fmt):
    return css_base(fmt) + (
        ".gr-rosca{width:100%;}"
        ".gr-rosca .ro{display:flex;align-items:center;gap:6mm;}"
        ".gr-rosca .ro svg{flex:none;}"
        ".gr-rosca .rs-f{fill:var(--c-texto-pequeno);}"
        ".gr-rosca .rs-fa{fill:var(--c-titulo);}"
        ".gr-rosca.rs-mar .rs-f{fill:var(--c-titulo);}"
        ".gr-rosca.rs-mar .rs-fa{fill:var(--c-destaque);}"
        ".gr-rosca .rs-s{stroke:var(--c-branco);stroke-width:.5;}"
        ".gr-rosca .rs-m{fill:var(--c-branco);stroke:var(--c-titulo);stroke-width:.3;}"
        ".gr-rosca .rs-ma{fill:var(--c-titulo);stroke:var(--c-titulo);stroke-width:.3;}"
        ".gr-rosca.rs-mar .rs-ma{fill:var(--c-destaque);stroke:var(--c-destaque);}"
        ".gr-rosca .rs-mt{fill:var(--c-titulo);font-weight:700;text-anchor:middle;}"
        ".gr-rosca .rs-mta{fill:var(--c-branco);font-weight:700;text-anchor:middle;}"
        ".gr-rosca .ro-l{flex:1 1 0;min-width:0;list-style:none;margin:0;padding:0;"
        "font-size:var(--pt-rotulo-desenho);line-height:1.3;}"
        ".gr-rosca .ro-l li{display:flex;align-items:center;gap:2.2mm;padding:1mm 0;"
        "border-bottom:var(--pt-filete-fino) solid var(--c-fio);}"
        ".gr-rosca .ro-l li:first-child{border-top:var(--pt-filete-fino) solid var(--c-fio);}"
        ".gr-rosca .ro-n{flex:none;display:inline-flex;align-items:center;justify-content:center;width:4.8mm;height:4.8mm;"
        "border:.8pt solid var(--c-titulo);border-radius:50%;font-style:normal;font-weight:700;line-height:1;"
        "color:var(--c-titulo);}"
        ".gr-rosca .ro-a .ro-n{background:var(--c-titulo);color:var(--c-branco);}"
        ".gr-rosca.rs-mar .ro-a .ro-n{background:var(--c-destaque);border-color:var(--c-destaque);}"
        ".gr-rosca .ro-s{flex:none;width:2.6mm;height:2.6mm;background:var(--c-texto-pequeno);}"
        ".gr-rosca.rs-mar .ro-s{background:var(--c-titulo);}"
        ".gr-rosca .ro-a .ro-s{background:var(--c-titulo);opacity:1!important;}"
        ".gr-rosca.rs-mar .ro-a .ro-s{background:var(--c-destaque);}"
        ".gr-rosca .ro-r{flex:1 1 0;min-width:0;color:var(--c-texto);}"
        ".gr-rosca .ro-a .ro-r{font-weight:700;color:var(--c-titulo);}"
        ".gr-rosca .ro-v{flex:none;font-weight:600;color:var(--c-texto);font-variant-numeric:lining-nums tabular-nums;}"
        ".gr-rosca .ro-p{flex:none;width:10mm;text-align:right;color:var(--c-texto-pequeno);"
        "font-variant-numeric:lining-nums tabular-nums;}"
        ".gr-rosca .ro-nota{margin:2mm 0 0;font-size:var(--pt-rodape-fonte);line-height:var(--ent-rodape-fonte);"
        "color:var(--c-texto-pequeno);}"
        "@media screen and (max-width:600px){.gr-rosca .ro{flex-direction:column;align-items:stretch;gap:3mm;}"
        ".gr-rosca .ro svg{align-self:center;}}"
    )


def _afastar(angulos, minimo):
    """Afasta marcadores vizinhos para nao se sobreporem (fatias pequenas), mantendo a ordem."""
    a = list(angulos)
    n = len(a)
    for _ in range(80):
        mexeu = False
        for i in range(n):
            j = (i + 1) % n
            d = (a[j] - a[i]) % (2 * math.pi)
            if d < minimo - 1e-9:
                f = (minimo - d) / 2
                a[i] -= f
                a[j] += f
                mexeu = True
        if not mexeu:
            break
    return a


def html(dados, fmt, largura_mm=None, ordenar=True, **opts):
    T = Tela(fmt, largura_mm)
    itens = exigir_itens(dados, "itens", NOME, minimo=2, maximo=MAX_PARTES)
    tom = dados.get("tom_resto", opts.get("tom_resto", "cinza"))
    if tom not in ("cinza", "marinho"):
        raise ValueError(f"{NOME}: tom_resto deve ser 'cinza' ou 'marinho'; veio {tom!r}")
    partes = []
    for i, it in enumerate(itens):
        if not isinstance(it, dict):
            raise ValueError(f"{NOME}: item {i + 1} deve ser um dict com rotulo e valor")
        r = exigir_texto(it.get("rotulo"), f"{NOME} item {i + 1}")
        v = exigir_numero(it.get("valor"), f"{NOME} item '{r}'")
        if v <= 0:
            raise ValueError(f"{NOME}: item '{r}' tem valor {v}; parte zerada nao entra na rosca")
        partes.append((r, v, bool(it.get("destaque"))))
    if sum(1 for p in partes if p[2]) > 1:
        raise ValueError(f"{NOME}: so uma parte pode ficar em destaque (uma cor para o dado)")
    if ordenar:
        partes.sort(key=lambda p: -p[1])
    S = min(46.0 if fmt == "a4" else 37.0, T.W * 0.42)
    R = S / 2 - (R_MARCA * 2 + 0.9)
    if R < 11:
        raise ValueError(f"{NOME}: largura de {T.W:.0f} mm estreita demais para a rosca; use pelo menos 80 mm")
    r = R * 0.58
    total = sum(v for _, v, _ in partes)
    c = casas_de([v for _, v, _ in partes], dados)
    pre, suf = dados.get("prefixo", ""), dados.get("sufixo", "")
    cx = cy = S / 2
    ang, a0 = [], -math.pi / 2
    fatias = []
    k = 0
    for i, (rot, v, d) in enumerate(partes):
        a1 = a0 + 2 * math.pi * v / total
        ang.append((a0 + a1) / 2)
        big = 1 if a1 - a0 > math.pi else 0
        pt = lambda rr, a: (cx + rr * math.cos(a), cy + rr * math.sin(a))
        x0, y0 = pt(R, a0)
        x1, y1 = pt(R, a1)
        x2, y2 = pt(r, a1)
        x3, y3 = pt(r, a0)
        if d:
            cls, op = "rs-fa rs-s", ""
        else:
            cls, op = "rs-f rs-s", f' fill-opacity="{TONS[k % len(TONS)]}"'
            k += 1
        fatias.append(f'<path d="M{x0:.2f} {y0:.2f}A{R:.2f} {R:.2f} 0 {big} 1 {x1:.2f} {y1:.2f}'
                      f'L{x2:.2f} {y2:.2f}A{r:.2f} {r:.2f} 0 {big} 0 {x3:.2f} {y3:.2f}Z" class="{cls}"{op}/>')
        a0 = a1
    Rm = R + R_MARCA + 0.9
    ang = _afastar(ang, 2 * math.asin(min(1.0, (2 * R_MARCA + 0.5) / (2 * Rm))))
    marcas = []
    for i, (a, (rot, v, d)) in enumerate(zip(ang, partes)):
        mx, my = cx + Rm * math.cos(a), cy + Rm * math.sin(a)
        marcas.append(f'<circle cx="{_n(mx)}" cy="{_n(my)}" r="{R_MARCA}" class="{"rs-ma" if d else "rs-m"}"/>'
                      + txt(mx, my + T.rot * 0.35, i + 1, T.rot, "rs-mta" if d else "rs-mt"))
    # centro: total, reduzido ate caber no furo
    valor = num(total, c, pre, suf)
    fs = T.dest
    while fs > T.rot and tw(valor, fs, 700) > 2 * r * 0.84:
        fs -= 0.1
    if tw(valor, fs, 700) > 2 * r * 0.84:
        raise ValueError(f"{NOME}: total '{valor}' nao cabe no centro; use 'sufixo' mais curto ou menos casas")
    centro = str(dados.get("centro", "total"))
    if tw(centro, T.leg) > 2 * r * 0.92:
        raise ValueError(f"{NOME}: texto de 'centro' ('{centro}') nao cabe no furo; use ate ~10 caracteres")
    meio = [txt(cx, cy + fs * 0.05, valor, fs, "td", "middle"),
            txt(cx, cy + fs * 0.05 + T.leg * 1.25, centro, T.leg, "", "middle")]
    desc = "; ".join(f"{rot} {num(v, c, pre, suf)}" for rot, v, _ in partes)
    svg_ = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_n(S)} {_n(S)}" width="{_n(S)}mm" height="{_n(S)}mm" '
            f'role="img" aria-label="{esc("Rosca: " + desc)}">{"".join(fatias)}{"".join(meio)}{"".join(marcas)}</svg>')
    linhas, k = [], 0
    for i, (rot, v, d) in enumerate(partes):
        pct = v / total * 100
        ptxt = "<1%" if pct < 0.5 else num(pct, 0, suf="%")
        if d:
            sw = ""
        else:
            sw = f' style="opacity:{TONS[k % len(TONS)]}"'
            k += 1
        linhas.append(f'<li class="{"ro-a" if d else ""}"><i class="ro-n">{i + 1}</i><i class="ro-s"{sw}></i>'
                      f'<span class="ro-r">{esc(rot)}</span><span class="ro-v">{esc(num(v, c, pre, suf))}</span>'
                      f'<span class="ro-p">{ptxt}</span></li>')
    nota = f'<p class="ro-nota">{esc(str(dados["nota"]))}</p>' if dados.get("nota") else ""
    mar = " rs-mar" if tom == "marinho" else ""
    return (f'<div class="gr gr-rosca{mar}" style="max-width:{_n(T.W)}mm"><div class="ro">{svg_}'
            f'<ul class="ro-l">{"".join(linhas)}</ul></div>{nota}</div>')
