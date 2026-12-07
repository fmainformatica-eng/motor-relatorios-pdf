"""Ficha 7 do MAPA-figuras: colunas por periodo, cada serie na sua escala, numeral a direita (v11 f.12, f.14)."""
from . import Tela, casas_de, css_base, exigir_itens, exigir_numero, exigir_texto, num, svg, tw, txt

NOME = "colunas"
PERGUNTA = "E ao longo do tempo?"
DADO = "1 a 3 séries nos mesmos períodos"
EXEMPLO = {
    "periodos": ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"],
    "series": [
        {"nome": "Chamados abertos", "valores": [48, 52, 61, 57, 66, 72, 69, 78, 84, 91]},
        {"nome": "Resolvidos no mesmo dia", "valores": [21, 25, 30, 33, 41, 47, 50, 58, 64, 73]},
    ],
}


def css(fmt):
    return css_base(fmt)


def _legivel(vals, idx_dest, pitch, fs, cas):
    """Indices que levam numero: todos se couberem; senao primeiro, maior e destaque."""
    todos = max(tw(num(v, cas), fs, 600) for v in vals) + 0.8 <= pitch
    return set(range(len(vals))) if todos else {0, vals.index(max(vals)), idx_dest}


def html(dados, fmt, largura_mm=None, **opts):
    T = Tela(fmt, largura_mm)
    per = [exigir_texto(x, f"{NOME} periodo {i + 1}") for i, x in enumerate(exigir_itens(dados, "periodos", NOME, 2))]
    ss = exigir_itens(dados, "series", NOME, 1, 3)
    series = []
    for i, s in enumerate(ss):
        if not isinstance(s, dict):
            raise ValueError(f"{NOME}: serie {i + 1} deve ser um dict com nome e valores")
        nome = exigir_texto(s.get("nome"), f"{NOME} serie {i + 1}")
        vs = s.get("valores")
        if not isinstance(vs, list) or len(vs) != len(per):
            raise ValueError(f"{NOME}: '{nome}' tem {len(vs) if isinstance(vs, list) else 0} valores para {len(per)} periodos")
        vs = [exigir_numero(v, f"{NOME} '{nome}'") for v in vs]
        if max(vs) <= 0:
            raise ValueError(f"{NOME}: '{nome}' so tem zeros")
        series.append((nome, vs, s.get("numeral"), casas_de(vs, s)))
    dest = dados.get("destaque", len(per) - 1)
    if not isinstance(dest, int) or isinstance(dest, bool) or not -len(per) <= dest < len(per):
        raise ValueError(f"{NOME}: 'destaque' deve ser o indice de um periodo")
    dest %= len(per)
    pre, suf = dados.get("prefixo", ""), dados.get("sufixo", "")
    fs, leg = T.rot, T.leg
    n = len(per)
    pitch = T.W / n
    larg = min(pitch * 0.58, 7.5)
    h_col = fs * 4.0
    cab = fs * 1.9
    gap = fs * 1.9
    p, y = [], 0.0
    for nome, vs, numeral, cas in series:
        p.append(txt(0, y + fs * 0.9, nome, fs, "ts"))
        p.append(txt(T.W, y + fs * 0.9 + 0.2, numeral if numeral is not None else num(vs[dest], cas, pre, suf), T.dest, "td", "end"))
        base = y + cab + h_col
        top_util = h_col - leg * 1.5
        show = _legivel(vs, dest, pitch, leg, cas)
        for i, v in enumerate(vs):
            h = top_util * v / max(vs)
            x = pitch * (i + 0.5) - larg / 2
            if h > 0:
                p.append(f'<rect x="{x:.2f}" y="{base - h:.2f}" width="{larg:.2f}" height="{h:.2f}" class="{"dado" if i == dest else "neutro"}"/>')
            if i in show:
                p.append(txt(pitch * (i + 0.5), base - h - 0.9, num(v, cas, pre, suf), leg, "td" if i == dest else "tv", "middle"))
        p.append(f'<line x1="0" y1="{base:.2f}" x2="{T.W:.2f}" y2="{base:.2f}" class="fio" stroke-width="{T.fio:.2f}"/>')
        y = base + gap
    # eixo dos periodos, uma vez so no pe (as series dividem os mesmos periodos)
    passo = 1
    while max(tw(x, leg) for x in per) + 1.2 > pitch * passo:
        passo += 1
    yb = y - gap + leg * 1.45
    for i, x in enumerate(per):
        if i % passo == 0 or i == dest:
            p.append(txt(pitch * (i + 0.5), yb, x, leg, "td" if i == dest else "", "middle"))
    return svg(T.W, yb + 0.8, p, "Colunas por periodo: " + "; ".join(f"{nm} {num(vs[dest], c, pre, suf)}" for nm, vs, _, c in series), NOME)
