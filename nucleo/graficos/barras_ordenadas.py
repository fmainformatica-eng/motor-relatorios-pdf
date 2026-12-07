"""Ficha 3 do MAPA-figuras: barras horizontais ordenadas com um destaque (v11 f.1, f.17)."""
from . import Tela, casas_de, css_base, esc, exigir_itens, exigir_numero, exigir_texto, num, svg, tw, txt

NOME = "barras_ordenadas"
PERGUNTA = "Quem é maior?"
DADO = "ranking de uma medida, com um item em destaque"
EXEMPLO = {
    "itens": [
        {"rotulo": "Atendimento", "valor": 42},
        {"rotulo": "Estoque", "valor": 31},
        {"rotulo": "Financeiro", "valor": 58, "destaque": True},
        {"rotulo": "Compras", "valor": 24},
        {"rotulo": "Expedição", "valor": 17},
    ],
    "sufixo": " h",
}


def css(fmt):
    return css_base(fmt)


def html(dados, fmt, largura_mm=None, ordenar=True, **opts):
    T = Tela(fmt, largura_mm)
    itens = exigir_itens(dados, "itens", NOME)
    linhas = []
    for i, it in enumerate(itens):
        if not isinstance(it, dict):
            raise ValueError(f"{NOME}: item {i + 1} deve ser um dict com rotulo e valor")
        linhas.append((exigir_texto(it.get("rotulo"), f"{NOME} item {i + 1}"),
                       exigir_numero(it.get("valor"), f"{NOME} item '{it.get('rotulo')}'"), bool(it.get("destaque"))))
    if ordenar:
        linhas.sort(key=lambda r: -r[1])
    maximo = max(v for _, v, _ in linhas)
    if maximo <= 0:
        raise ValueError(f"{NOME}: todos os valores sao zero; nao ha o que ordenar")
    c = casas_de([v for _, v, _ in linhas], dados)
    pre, suf = dados.get("prefixo", ""), dados.get("sufixo", "")
    fs = T.rot
    rotulo_w = max(tw(r, fs, 700 if d else 400) for r, _, d in linhas) + 3.2
    if rotulo_w > T.W * 0.5:
        raise ValueError(f"{NOME}: rotulo longo demais para a largura de {T.W:.0f} mm; encurte o texto")
    val_w = max(tw(num(v, c, pre, suf), fs, 600) for _, v, _ in linhas) + 2
    x0, x1 = rotulo_w, T.W - val_w
    passo, alt = fs * 2.15, fs * 1.18
    H = passo * len(linhas)
    p = [f'<line x1="{x0:.2f}" y1="0" x2="{x0:.2f}" y2="{H:.2f}" class="fio" stroke-width="{T.fio:.2f}"/>']
    for k, (r, v, d) in enumerate(linhas):
        cy = passo * (k + 0.5)
        L = (x1 - x0) * v / maximo
        p.append(txt(x0 - 2.2, cy + fs * 0.35, r, fs, "td" if d else "", "end"))
        if L > 0:
            p.append(f'<rect x="{x0:.2f}" y="{cy - alt / 2:.2f}" width="{L:.2f}" height="{alt:.2f}" class="{"dado" if d else "neutro"}"/>')
        p.append(txt(x0 + L + 1.6, cy + fs * 0.35, num(v, c, pre, suf), fs, "td" if d else "tv"))
    return svg(T.W, H, p, "Barras ordenadas: " + "; ".join(f"{r} {num(v, c, pre, suf)}" for r, v, _ in linhas), NOME)
