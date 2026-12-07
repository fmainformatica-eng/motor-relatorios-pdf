"""Ficha 8 do MAPA-figuras: linha com rotulo direto no fim, sem legenda nem grade (v11 f.13)."""
from . import Tela, casas_de, css_base, exigir_itens, exigir_numero, exigir_texto, num, svg, tw, txt

NOME = "linha"
PERGUNTA = "Subiu ou caiu?"
DADO = "1 a 4 séries em poucos períodos, uma em destaque"
EXEMPLO = {
    "periodos": ["Jul", "Ago", "Set", "Out", "Nov"],
    "series": [
        {"nome": "Com o sistema", "valores": [18.2, 14.1, 10.3, 7.4, 4.6], "destaque": True},
        {"nome": "Planilha", "valores": [17.6, 17.9, 18.4, 18.1, 18.8]},
    ],
    "sufixo": "%",
}


def css(fmt):
    return css_base(fmt)


def html(dados, fmt, largura_mm=None, **opts):
    T = Tela(fmt, largura_mm)
    per = [exigir_texto(x, f"{NOME} periodo {i + 1}") for i, x in enumerate(exigir_itens(dados, "periodos", NOME, 2, 24))]
    series = []
    for i, s in enumerate(exigir_itens(dados, "series", NOME, 1, 4)):
        if not isinstance(s, dict):
            raise ValueError(f"{NOME}: serie {i + 1} deve ser um dict com nome e valores")
        nome = exigir_texto(s.get("nome"), f"{NOME} serie {i + 1}")
        vs = s.get("valores")
        if not isinstance(vs, list) or len(vs) != len(per):
            raise ValueError(f"{NOME}: '{nome}' tem {len(vs) if isinstance(vs, list) else 0} valores para {len(per)} periodos")
        series.append((nome, [exigir_numero(v, f"{NOME} '{nome}'", negativo=True) for v in vs], bool(s.get("destaque"))))
    if not any(d for *_, d in series):
        series[0] = (series[0][0], series[0][1], True)
    todos = [v for _, vs, _ in series for v in vs]
    c = casas_de(todos, dados)
    pre, suf = dados.get("prefixo", ""), dados.get("sufixo", "")
    fs, leg = T.rot, T.leg
    # area do fim: "valor  nome" de cada serie, a direita da ultima ponta
    fim_w = max(tw(num(vs[-1], c, pre, suf), fs, 700) + 1.6 + tw(nm, fs) for nm, vs, _ in series) + 3
    if fim_w > T.W * 0.5:
        raise ValueError(f"{NOME}: nomes de serie longos demais para {T.W:.0f} mm")
    x0, x1 = tw(num(series[0][1][0], c, pre, suf), fs, 600) / 2 + 1, T.W - fim_w
    topo, h = fs * 1.9, fs * 8.0
    lo, hi = min(todos), max(todos)
    if hi == lo:
        hi, lo = hi + 1, lo - 1
    Y = lambda v: topo + h * (1 - (v - lo) / (hi - lo))
    X = lambda i: x0 + (x1 - x0) * i / (len(per) - 1)
    p = []
    ordem = sorted(series, key=lambda s: s[2])  # destaque por ultimo (por cima)
    fins = []
    for nm, vs, d in ordem:
        pts = " ".join(f"{X(i):.2f},{Y(v):.2f}" for i, v in enumerate(vs))
        p.append(f'<polyline points="{pts}" class="{"linha-d" if d else "linha-n"}" stroke-width="{0.62 if d else 0.38:.2f}"/>')
        for i, v in enumerate(vs):
            ult = i == len(vs) - 1
            r = 1.25 if (ult and d) else (0.9 if d or ult else 0.0)
            if r:
                p.append(f'<circle cx="{X(i):.2f}" cy="{Y(v):.2f}" r="{r}" class="{"dado" if d else "ponto-n"}"/>')
            if i < len(vs) - 1 and (d or i == 0):  # valores no proprio ponto: serie em destaque inteira, as outras no inicio
                acima = d or Y(v) <= Y(series[0][1][0])
                p.append(txt(X(i), Y(v) - 2.0 if acima else Y(v) + leg * 1.2 + 0.6, num(v, c, pre, suf), leg, "td" if d else "tv", "middle"))
        fins.append([Y(vs[-1]), nm, vs[-1], d])
    # rotulo direto no fim, sem legenda; afasta os que colidiriam
    fins.sort(key=lambda f: f[0])
    sep = fs * 1.35
    for j in range(1, len(fins)):
        fins[j][0] = max(fins[j][0], fins[j - 1][0] + sep)
    for y, nm, v, d in fins:
        s = num(v, c, pre, suf)
        p.append(txt(x1 + 2.4, y + fs * 0.35, s, fs, "td" if d else "tv"))
        p.append(txt(x1 + 2.4 + tw(s, fs, 700) + 1.6, y + fs * 0.35, nm, fs, "td" if d else ""))
    base = topo + h + fs * 1.6
    p.append(f'<line x1="0" y1="{base - fs * 1.15:.2f}" x2="{x1 + 0.5:.2f}" y2="{base - fs * 1.15:.2f}" class="fio" stroke-width="{T.fio:.2f}"/>')
    passo = 1
    while max(tw(x, leg) for x in per) + 2 > (x1 - x0) / (len(per) - 1) * passo:
        passo += 1
    for i, x in enumerate(per):
        if i % passo == 0 or i == len(per) - 1:
            p.append(txt(X(i), base + leg * 0.9, x, leg, "", "middle"))
    return svg(T.W, base + leg * 1.4, p, "Linha: " + "; ".join(f"{nm} de {num(vs[0], c, pre, suf)} a {num(vs[-1], c, pre, suf)}" for nm, vs, _ in series), NOME)
