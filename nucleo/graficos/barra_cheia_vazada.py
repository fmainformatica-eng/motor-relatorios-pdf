"""Ficha 5 do MAPA-figuras: barra cheia (medido) contra barra vazada (estimativa) com faixa e ponto (v11 f.12, f.15, f.35)."""
from . import Tela, casas_de, css_base, exigir_itens, exigir_numero, exigir_texto, num, svg, tw, txt

NOME = "barra_cheia_vazada"
PERGUNTA = "Quanto, e com que incerteza?"
DADO = "valor medido ou estimado, com faixa quando estimado"
EXEMPLO = {
    "itens": [
        {"rotulo": "Chamados por mes", "valor": 310, "natureza": "medido"},
        {"rotulo": "Horas de triagem", "valor": 96, "natureza": "medido"},
        {"rotulo": "Chamados evitados", "valor": 120, "natureza": "estimado", "faixa": [80, 170]},
        {"rotulo": "Horas liberadas", "valor": 64, "natureza": "estimado", "faixa": [40, 90]},
    ],
}
_NAT = {"medido": "medido", "estimado": "estimativa"}


def css(fmt):
    return css_base(fmt)


def html(dados, fmt, largura_mm=None, **opts):
    T = Tela(fmt, largura_mm)
    itens = exigir_itens(dados, "itens", NOME)
    linhas = []
    for i, it in enumerate(itens):
        if not isinstance(it, dict):
            raise ValueError(f"{NOME}: item {i + 1} deve ser um dict")
        r = exigir_texto(it.get("rotulo"), f"{NOME} item {i + 1}")
        v = exigir_numero(it.get("valor"), f"{NOME} '{r}'")
        nat = it.get("natureza", "medido")
        if nat not in _NAT:
            raise ValueError(f"{NOME}: '{r}' tem natureza {nat!r}; use 'medido' ou 'estimado'")
        fx = it.get("faixa")
        if nat == "estimado":
            if not (isinstance(fx, list) and len(fx) == 2):
                raise ValueError(f"{NOME}: '{r}' e estimado e precisa de faixa [minimo, maximo]")
            lo, hi = exigir_numero(fx[0], f"{NOME} '{r}' faixa"), exigir_numero(fx[1], f"{NOME} '{r}' faixa")
            if not lo <= v <= hi:
                raise ValueError(f"{NOME}: '{r}' tem valor {v:g} fora da faixa {lo:g} a {hi:g}")
        elif fx is not None:
            raise ValueError(f"{NOME}: '{r}' e medido e nao leva faixa; marque natureza 'estimado'")
        linhas.append((r, v, nat, fx))
    c = casas_de([x for _, v, _, f in linhas for x in ([v] + (f or []))], dados)
    pre, suf = dados.get("prefixo", ""), dados.get("sufixo", "")
    maximo = max((f[1] if f else v) for _, v, _, f in linhas)
    if maximo <= 0:
        raise ValueError(f"{NOME}: todos os valores sao zero")
    fs, leg = T.rot, T.leg
    rotulo_w = max(tw(r, fs) for r, *_ in linhas) + 3.2

    def fim(v, nat, f):
        a = num(v, c, pre, suf)
        b = f"{num(f[0], c)} a {num(f[1], c, pre, suf)}" if f else ""
        return a, b, _NAT[nat]

    val_w = max(tw(a, fs, 600) + (tw(b, leg) + 2 if b else 0) + tw(n, leg) + 4 for a, b, n in (fim(v, n_, f) for _, v, n_, f in linhas))
    if rotulo_w + val_w > T.W * 0.8:
        raise ValueError(f"{NOME}: rotulos e valores largos demais para {T.W:.0f} mm")
    x0, x1 = rotulo_w, T.W - val_w
    passo, alt = fs * 2.3, fs * 1.18
    H = passo * len(linhas)
    sw = T.fio * 1.6
    p = [f'<line x1="{x0:.2f}" y1="0" x2="{x0:.2f}" y2="{H:.2f}" class="fio" stroke-width="{T.fio:.2f}"/>']
    esc_x = lambda v: x0 + (x1 - x0) * v / maximo
    for k, (r, v, nat, f) in enumerate(linhas):
        cy = passo * (k + 0.5)
        p.append(txt(x0 - 2.2, cy + fs * 0.35, r, fs, "", "end"))
        L = esc_x(v) - x0
        if nat == "medido":
            p.append(f'<rect x="{x0:.2f}" y="{cy - alt / 2:.2f}" width="{L:.2f}" height="{alt:.2f}" class="dado"/>')
            ex = esc_x(v)
        else:  # estimativa: so contorno; faixa em fio fino com travessas; ponto no valor
            p.append(f'<rect x="{x0 + sw / 2:.2f}" y="{cy - alt / 2 + sw / 2:.2f}" width="{max(L - sw, 0):.2f}" height="{alt - sw:.2f}" class="vazado" stroke-width="{sw:.2f}"/>')
            xa, xb = esc_x(f[0]), esc_x(f[1])
            p.append(f'<path d="M{xa:.2f} {cy:.2f}H{xb:.2f}M{xa:.2f} {cy - alt * 0.32:.2f}V{cy + alt * 0.32:.2f}M{xb:.2f} {cy - alt * 0.32:.2f}V{cy + alt * 0.32:.2f}" class="vazado" stroke-width="{sw:.2f}"/>')
            p.append(f'<circle cx="{esc_x(v):.2f}" cy="{cy:.2f}" r="{alt * 0.3:.2f}" class="dado"/>')
            ex = xb
        a, b, n = fim(v, nat, f)
        x = ex + 2.2
        p.append(txt(x, cy + fs * 0.35, a, fs, "td"))
        x += tw(a, fs, 700) + 2
        if b:
            p.append(txt(x, cy + fs * 0.35, b, leg))
            x += tw(b, leg) + 2
        p.append(txt(x, cy + fs * 0.35, n, leg))
    return svg(T.W, H, p, "Medido e estimado: " + "; ".join(f"{r} {num(v, c, pre, suf)} ({_NAT[n]})" for r, v, n, _ in linhas), NOME)
