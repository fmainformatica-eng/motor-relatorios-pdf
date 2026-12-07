"""Ficha 4 do MAPA-figuras: barra em 3 estados com colunas numericas a direita (v11 f.9)."""
from . import Tela, css_base, exigir_itens, exigir_numero, exigir_texto, num, svg, tw, txt

NOME = "barras_estados"
PERGUNTA = "Quantos do total cada item cobre, por inteiro, em parte ou não?"
DADO = "3 contagens por item, que somam o total"
EXEMPLO = {
    "estados": ["Inteiro", "Em parte", "Não"],
    "itens": [
        {"rotulo": "Plataforma A", "valores": [24, 7, 4]},
        {"rotulo": "Plataforma B", "valores": [19, 10, 6]},
        {"rotulo": "Plataforma C", "valores": [14, 12, 9]},
        {"rotulo": "Plataforma D", "valores": [9, 11, 15]},
        {"rotulo": "Plataforma E", "valores": [4, 8, 23]},
    ],
}


def css(fmt):
    return css_base(fmt)


def html(dados, fmt, largura_mm=None, **opts):
    T = Tela(fmt, largura_mm)
    estados = exigir_itens(dados, "estados", NOME, 3, 3)
    estados = [exigir_texto(s, f"{NOME} estado {i + 1}") for i, s in enumerate(estados)]
    itens = exigir_itens(dados, "itens", NOME)
    linhas = []
    for i, it in enumerate(itens):
        if not isinstance(it, dict):
            raise ValueError(f"{NOME}: item {i + 1} deve ser um dict com rotulo e valores")
        r = exigir_texto(it.get("rotulo"), f"{NOME} item {i + 1}")
        vs = it.get("valores")
        if not isinstance(vs, list) or len(vs) != 3:
            raise ValueError(f"{NOME}: '{r}' precisa de 3 valores (um por estado)")
        linhas.append((r, [exigir_numero(v, f"{NOME} '{r}'") for v in vs]))
    for r, vs in linhas:
        if not all(float(v).is_integer() for v in vs):
            raise ValueError(f"{NOME}: '{r}' tem contagem nao inteira")
    total = dados.get("total") or max(sum(v) for _, v in linhas)
    exigir_numero(total, f"{NOME} total")
    for r, vs in linhas:
        if sum(vs) > total:
            raise ValueError(f"{NOME}: '{r}' soma {sum(vs):g}, acima do total {total:g}")
    fs = T.rot
    rotulo_w = max(tw(r, fs) for r, _ in linhas) + 3.2
    col_w = max(max(tw(s, fs, 600) for s in estados), tw(num(total, 0), fs, 600)) + 1.5
    cols_w = col_w * 3 + 5 * 2
    if rotulo_w + cols_w > T.W * 0.7:
        raise ValueError(f"{NOME}: rotulos longos demais para {T.W:.0f} mm")
    x0, x1 = rotulo_w, T.W - cols_w - 3
    passo, alt = fs * 2.15, fs * 1.18
    topo = fs * 2.3                      # cabecalho das colunas
    H = topo + passo * len(linhas)
    cx = [T.W - col_w * (3 - j) - 5 * (2 - j) for j in range(3)]  # borda esquerda de cada coluna
    p = []
    marca = ("dado", "neutro", "neutro2")
    for j, s in enumerate(estados):  # cabecalho: quadrado do estado + nome (a chave da cor fica na propria coluna)
        p.append(f'<rect x="{cx[j] + col_w - tw(s, fs, 600) - fs * 0.95 - 0.6:.2f}" y="{topo - fs * 1.55:.2f}" width="{fs * 0.65:.2f}" height="{fs * 0.65:.2f}" class="{marca[j]}"/>')
        p.append(txt(cx[j] + col_w, topo - fs * 0.95 + fs * 0.35, s, fs, "ts", "end"))
    p.append(f'<line x1="0" y1="{topo - fs * 0.35:.2f}" x2="{T.W:.2f}" y2="{topo - fs * 0.35:.2f}" class="fio" stroke-width="{T.fio:.2f}"/>')
    for k, (r, vs) in enumerate(linhas):
        cy = topo + passo * (k + 0.5)
        p.append(txt(x0 - 2.2, cy + fs * 0.35, r, fs, "", "end"))
        x = x0
        for j, v in enumerate(vs):
            w = (x1 - x0) * v / total
            if w > 0:
                p.append(f'<rect x="{x:.2f}" y="{cy - alt / 2:.2f}" width="{w:.2f}" height="{alt:.2f}" class="{marca[j]}"/>')
            x += w
        rest = total - sum(vs)
        if rest > 0:  # faixa nao classificada: so o trilho do total, sem cor
            p.append(f'<rect x="{x:.2f}" y="{cy - alt / 2:.2f}" width="{(x1 - x):.2f}" height="{alt:.2f}" class="vazado" stroke-width="{T.fio:.2f}" stroke-opacity=".4"/>')
        for j, v in enumerate(vs):
            p.append(txt(cx[j] + col_w, cy + fs * 0.35, num(v), fs, "td" if j == 0 else "tv", "end"))
    return svg(T.W, H, p, "Barras em tres estados: " + "; ".join(f"{r} {'/'.join(num(v) for v in vs)}" for r, vs in linhas), NOME)
