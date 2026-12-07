"""Faixa de KPIs em fundo marinho: 3 a 5 numeros grandes com icone de traco e rotulo, um em destaque petroleo.

Peca de fundo cheio: so UMA por folha (MAPA-figuras, secao c, R2); nao combine com painel_capitulo na mesma folha.
O destaque e um bloco petroleo dentro da faixa (no maximo um). Icones de traco simples embutidos (campo 'icone').
"""
from . import Tela, css_base, esc, exigir_itens, exigir_texto, tw, _n
from . import PT_MM, tokens

NOME = "kpi_marinho"
PERGUNTA = "Quais sao os numeros que importam?"
DADO = "3 a 5 numeros: valor, rotulo; opcionais prefixo, sufixo, icone e destaque (um so); nota opcional"
EXEMPLO = {
    "numeros": [
        {"icone": "pessoas", "valor": "128", "rotulo": "pessoas na base de exemplo"},
        {"icone": "calendario", "valor": "12", "sufixo": "meses", "rotulo": "de histórico fictício"},
        {"icone": "grafico", "valor": "96", "sufixo": "%", "rotulo": "das etapas no prazo", "destaque": True},
        {"icone": "documento", "valor": "1.240", "rotulo": "documentos de exemplo"},
    ],
    "nota": "Dados de exemplo, fictícios.",
}

# Icones de traco (viewBox 24, traco 1.5, sem preenchimento). Cor vem do CSS.
ICONES = {
    "pessoas": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6"/><circle cx="17.5" cy="9" r="2.4"/><path d="M17 14.2c2.4.3 4 2.2 4 5.3"/>',
    "relogio": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.2 2"/>',
    "grafico": '<path d="M4 4v16h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    "moeda": '<circle cx="12" cy="12" r="8.5"/><path d="M14.6 9.2c-.5-.9-1.5-1.4-2.7-1.4-1.6 0-2.7.8-2.7 2 0 3 5.6 1.3 5.6 4.2 0 1.2-1.1 2-2.8 2-1.3 0-2.4-.5-3-1.5M12 6.3v1.5M12 16.2v1.5"/>',
    "alvo": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1.2"/>',
    "documento": '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4"/><path d="M9.5 12h6M9.5 15.5h6"/>',
    "predio": '<path d="M5 20.5V4.5h9v16"/><path d="M14 9.5h5v11"/><path d="M3.5 20.5h17"/><path d="M8 8h3M8 11.5h3M8 15h3"/>',
    "selo": '<circle cx="12" cy="9.5" r="5"/><path d="M9 14l-1.5 6.5 4.5-2.5 4.5 2.5L15 14"/>',
    "caixa": '<path d="M3.5 7.5L12 3.5l8.5 4v9L12 20.5l-8.5-4z"/><path d="M3.5 7.5L12 11.5l8.5-4M12 11.5v9"/>',
    "caminhao": '<path d="M2.5 6.5h11v10h-11z"/><path d="M13.5 10h4l3 3v3.5h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="M8 12.3l2.8 2.8 5.4-5.6"/>',
    "calendario": '<rect x="4" y="5.5" width="16" height="14.5" rx="1.5"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>',
    "raio": '<path d="M13 3L5.5 13.5H12L11 21l7.5-10.5H12z"/>',
    "escudo": '<path d="M12 3.5l7 2.5v5.5c0 4.2-3 7.5-7 9-4-1.5-7-4.8-7-9V6z"/><path d="M9 12l2.2 2.2 4-4.4"/>',
}
PAD_MM = 3.4          # respiro lateral de cada numero
RAZAO_UNIDADE = 0.46  # sufixo a 46% do algarismo, nunca abaixo da legenda


def css(fmt):
    ic = 8.0 if fmt == "a4" else 6.6
    return css_base(fmt) + (
        ".gr-kpi_marinho .km{display:grid;grid-template-columns:repeat(var(--km-n),minmax(0,1fr));"
        "background:var(--c-titulo);color:var(--c-branco);-webkit-print-color-adjust:exact;print-color-adjust:exact;"
        "font-variant-numeric:lining-nums;}"
        ".gr-kpi_marinho .km-i{padding:%(pt)s %(p)smm %(pb)s;min-width:0;"
        "border-left:var(--pt-filete-fino) solid color-mix(in srgb,var(--c-branco) 28%%,transparent);}"
        ".gr-kpi_marinho .km-i:first-child{border-left:0;}"
        ".gr-kpi_marinho .km-d{background:var(--c-destaque);border-left-color:transparent;}"
        ".gr-kpi_marinho .km-d + .km-i{border-left-color:transparent;}"
        ".gr-kpi_marinho .km-ic{display:block;width:%(ic)smm;height:%(ic)smm;max-width:none;margin:0 0 2.4mm;"
        "fill:none;stroke:var(--c-sobre-escuro-rotulo);stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;}"
        ".gr-kpi_marinho .km-d .km-ic{stroke:var(--c-branco);}"
        ".gr-kpi_marinho .km-v{font-size:var(--km-pt);font-weight:700;line-height:1;white-space:nowrap;color:var(--c-branco);}"
        ".gr-kpi_marinho .km-v u{text-decoration:none;font-weight:600;font-size:max(46%%,var(--pt-legenda));padding:0 .2em;}"
        ".gr-kpi_marinho .km-l{margin:2mm 0 0;font-size:var(--pt-legenda);line-height:1.3;color:var(--c-sobre-escuro-rotulo);}"
        ".gr-kpi_marinho .km-d .km-l{color:var(--c-sobre-escuro-texto);}"
        ".gr-kpi_marinho .km-nota{margin:2mm 0 0;font-size:var(--pt-rodape-fonte);line-height:var(--ent-rodape-fonte);"
        "color:var(--c-texto-pequeno);}"
        "@media screen and (max-width:600px){.gr-kpi_marinho .km{grid-template-columns:minmax(0,1fr);}"
        ".gr-kpi_marinho .km-i{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:3.4mm;align-items:center;"
        "border-left:0;border-top:var(--pt-filete-fino) solid color-mix(in srgb,var(--c-branco) 28%%,transparent);}"
        ".gr-kpi_marinho .km-i:first-child{border-top:0;}"
        ".gr-kpi_marinho .km-ic{grid-row:1 / span 2;margin:0;}"
        ".gr-kpi_marinho .km-v,.gr-kpi_marinho .km-l{grid-column:2;}"
        ".gr-kpi_marinho .km-l{margin-top:1mm;}}"
        % {"p": PAD_MM, "ic": ic, "pt": "4.2mm" if fmt == "a4" else "3.2mm", "pb": "4mm" if fmt == "a4" else "3mm"}
    )


def _valor(n):
    s = ""
    if n.get("prefixo"):
        s += f"<u>{esc(str(n['prefixo']))}</u>"
    s += esc(str(n["valor"]))
    if n.get("sufixo"):
        s += f"<u>{esc(str(n['sufixo']))}</u>"
    return s


def _largura_texto(n, pt):
    """Largura em mm do valor com prefixo e sufixo, no tamanho pt do algarismo."""
    fs = pt * PT_MM
    w = tw(str(n["valor"]), fs, 700)
    for k in ("prefixo", "sufixo"):
        if n.get(k):
            w += tw(str(n[k]), max(fs * RAZAO_UNIDADE, 8.3 * PT_MM), 600) + fs * 0.4
    return w


def html(dados, fmt, largura_mm=None, **opts):
    T = Tela(fmt, largura_mm)
    nums = exigir_itens(dados, "numeros", NOME, minimo=3, maximo=5)
    itens = []
    for i, n in enumerate(nums):
        if not isinstance(n, dict):
            raise ValueError(f"{NOME}: numero {i + 1} deve ser um dict com valor e rotulo")
        if not str(n.get("valor", "")).strip():
            raise ValueError(f"{NOME}: numero {i + 1} sem 'valor'")
        exigir_texto(n.get("rotulo"), f"{NOME} numero {i + 1}")
        ic = n.get("icone")
        if ic is not None and ic not in ICONES:
            raise ValueError(f"{NOME}: icone '{ic}' nao existe. Disponiveis: {', '.join(ICONES)}")
        itens.append(n)
    if sum(1 for n in itens if n.get("destaque")) > 1:
        raise ValueError(f"{NOME}: so um numero pode ficar em destaque")
    base = tokens.carregar(fmt)["escala"]["numero_grande"]["alvo"]
    util = T.W / len(itens) - 2 * PAD_MM
    f = 0.85
    while f >= 0.4 and any(_largura_texto(n, base * f) > util for n in itens):
        f -= 0.02
    if f < 0.4:
        raise ValueError(f"{NOME}: valor longo demais para {len(itens)} numeros em {T.W:.0f} mm; encurte ou use menos numeros")
    cel = []
    for n in itens:
        ic = f'<svg class="km-ic" viewBox="0 0 24 24" aria-hidden="true">{ICONES[n["icone"]]}</svg>' if n.get("icone") else ""
        cel.append(f'<div class="km-i{" km-d" if n.get("destaque") else ""}">{ic}'
                   f'<div class="km-v">{_valor(n)}</div><p class="km-l">{esc(str(n["rotulo"]))}</p></div>')
    nota = f'<p class="km-nota">{esc(str(dados["nota"]))}</p>' if dados.get("nota") else ""
    return (f'<div class="gr gr-kpi_marinho" style="max-width:{_n(T.W)}mm"><div class="km" '
            f'style="--km-n:{len(itens)};--km-pt:{base * f:.1f}pt">{"".join(cel)}</div>{nota}</div>')
