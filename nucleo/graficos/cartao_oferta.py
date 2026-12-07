"""Cartao de uma oferta: titulo, linha de numeros grandes (numero sobre linha fina, sem fundo), 3 a 5 itens e a condicao."""
from . import PT_MM, Tela, _n, exigir_dict, exigir_itens, exigir_texto, tw
from . import _relatorio as R

NOME = "cartao_oferta"
PERGUNTA = "O que a oferta entrega, por quanto e sob qual condição?"
DADO = ("titulo; numeros[1 a 4 de {valor, rotulo, prefixo?, sufixo?, id?}] (a linha de número grande); itens[3 a 5, texto ou "
        "{rotulo?, texto}]; condicao (texto); selo? e estimativa? (true = selo tracejado); condicao_rotulo? (padrão 'Condição'). "
        "'valor' ja vem formatado; com 'id' de numeros.json vai em <span data-n>.")
EXEMPLO = {
    "titulo": "Plano Exemplo Essencial",
    "selo": "medido",
    "numeros": [
        {"valor": "12", "sufixo": "dias", "rotulo": "para a primeira entrega"},
        {"prefixo": "R$", "valor": "4,2 mil", "rotulo": "por mês, de exemplo"},
        {"valor": "3", "rotulo": "usuários incluídos"},
    ],
    "itens": [
        {"rotulo": "Para quem", "texto": "equipes pequenas que querem organizar pedidos e prazos"},
        {"rotulo": "O que entrega", "texto": "painel de acompanhamento, relatório mensal e suporte"},
        {"rotulo": "Como começa", "texto": "reunião de ajuste e carga inicial dos dados de exemplo"},
        {"rotulo": "Estado", "texto": "oferta fictícia, usada só para demonstrar o cartão"},
    ],
    "condicao": "Valor de exemplo, sujeito a ajuste conforme o volume de pedidos.",
}
GRANDE_PT = 16.0        # numero grande (menor que o numero_grande dos tokens, que e de capa)
MINIMO_PT = 11.0        # encolhe o numero ate aqui antes de dar erro
ROTULO_MM = 25.0        # coluna do rotulo de cada item


def css(fmt):
    return R.css_comum(NOME, fmt) + (
        ".gr-cartao_oferta .cartao{border:.5pt solid var(--c-fio);padding:3.2mm 4mm 3mm;display:flex;flex-direction:column;"
        "gap:2.6mm;height:100%%;}"
        ".gr-cartao_oferta .co-h{display:flex;align-items:center;justify-content:space-between;gap:3mm;"
        "border-bottom:.5pt solid var(--c-titulo);padding-bottom:1.2mm;}"
        ".gr-cartao_oferta .co-t{font-size:10pt;font-weight:700;line-height:1.2;color:var(--c-titulo);}"
        ".gr-cartao_oferta .co-n{display:grid;column-gap:5mm;}"
        ".gr-cartao_oferta .co-v{border-top:.5pt solid var(--c-titulo);padding-top:1.2mm;min-width:0;}"
        ".gr-cartao_oferta .co-g{font-weight:700;color:var(--c-titulo);line-height:1.1;white-space:nowrap;}"
        ".gr-cartao_oferta .co-g u{text-decoration:none;font-size:%(c)spt;font-weight:600;}"
        ".gr-cartao_oferta .co-g u.p{padding-right:.9mm;}.gr-cartao_oferta .co-g u.s{padding-left:.9mm;}"
        ".gr-cartao_oferta .co-l{font-size:%(c)spt;line-height:1.25;color:var(--c-texto-pequeno);margin-top:.6mm;}"
        ".gr-cartao_oferta .co-i{list-style:none;margin:0;padding:0;}"
        ".gr-cartao_oferta .co-i li{display:grid;grid-template-columns:%(r)smm minmax(0,1fr);column-gap:3mm;align-items:baseline;"
        "padding:1.1mm 0;border-bottom:.4pt solid var(--c-fio);font-size:%(c)spt;line-height:1.25;color:var(--c-texto);}"
        ".gr-cartao_oferta .co-i li.s{grid-template-columns:3mm minmax(0,1fr);column-gap:2mm;}"
        ".gr-cartao_oferta .co-i li.s:before{content:'';width:1.4mm;height:1.4mm;background:var(--c-destaque);align-self:center;}"
        ".gr-cartao_oferta .co-i li:last-child{border-bottom:0;}"
        ".gr-cartao_oferta .co-r{font-size:%(m)spt;font-weight:700;color:var(--c-titulo);line-height:1.3;}"
        ".gr-cartao_oferta .co-c{margin:auto 0 0;padding-top:1.4mm;border-top:.5pt solid var(--c-fio);font-size:%(c)spt;"
        "line-height:1.3;color:var(--c-texto-pequeno);}"
        ".gr-cartao_oferta .co-c b{color:var(--c-titulo);font-weight:700;}"
        % {"c": R.CORPO_PT, "m": R.MIUDO_PT, "r": ROTULO_MM}
    )


def _numeros(lst, largura_col):
    cel = []
    for i, n in enumerate(lst, 1):
        if not isinstance(n, dict):
            raise ValueError(f"{NOME}: numero {i} deve ser um dict com valor e rotulo")
        v = exigir_texto(str(n.get("valor", "")), f"{NOME} numero {i} (valor)")
        rot = exigir_texto(n.get("rotulo"), f"{NOME} numero {i}")
        extras = [str(n[k]) for k in ("prefixo", "sufixo") if n.get(k)]
        pt = GRANDE_PT
        while pt > MINIMO_PT and tw(v, pt * PT_MM, 700) + sum(tw(x, R.CORPO_PT * PT_MM, 600) + 1.6 for x in extras) > largura_col:
            pt -= 0.5
        if pt <= MINIMO_PT and tw(v, pt * PT_MM, 700) + sum(tw(x, R.CORPO_PT * PT_MM, 600) + 1.6 for x in extras) > largura_col:
            raise ValueError(f"{NOME}: valor {v!r} longo demais para {len(lst)} numeros em {largura_col:.0f} mm por coluna")
        pre = f"<u class=\"p\">{R.texto(n['prefixo'])}</u>" if n.get("prefixo") else ""
        suf = f"<u class=\"s\">{R.texto(n['sufixo'])}</u>" if n.get("sufixo") else ""
        cel.append(f'<div class="co-v"><div class="co-g" style="font-size:{pt}pt">{pre}{R.valor(v, n.get("id"))}{suf}</div>'
                   f'<div class="co-l">{R.texto(rot)}</div></div>')
    return "".join(cel)


def html(dados, fmt, largura_mm=None, **opts):
    """Cartão de oferta: título (com selo opcional), números grandes sobre linha fina, 3 a 5 itens e a condição ao pé."""
    T = Tela(fmt, largura_mm)
    exigir_dict(dados, NOME)
    titulo = exigir_texto(dados.get("titulo"), f"{NOME} titulo")
    interno = T.W - 8.0
    lst = exigir_itens(dados, "numeros", NOME, minimo=1, maximo=4)
    tiles = _numeros(lst, (interno - 5.0 * (len(lst) - 1)) / len(lst))
    itens = []
    for i, it in enumerate(exigir_itens(dados, "itens", NOME, minimo=3, maximo=5), 1):
        if isinstance(it, str):
            itens.append(f'<li class="s"><span>{R.texto(exigir_texto(it, f"{NOME} item {i}"))}</span></li>')
        elif isinstance(it, dict):
            txt = exigir_texto(it.get("texto"), f"{NOME} item {i}")
            if it.get("rotulo"):
                rot = exigir_texto(it["rotulo"], f"{NOME} item {i} (rotulo)")
                itens.append(f'<li><span class="co-r{R.rotulo_classe(rot)}">{R.texto(rot)}</span><span>{R.texto(txt)}</span></li>')
            else:
                itens.append(f'<li class="s"><span>{R.texto(txt)}</span></li>')
        else:
            raise ValueError(f"{NOME}: item {i} deve ser texto ou dict com texto")
    cond = exigir_texto(dados.get("condicao"), f"{NOME} condicao")
    rot_c = dados.get("condicao_rotulo", "Condição")
    selo = ""
    if dados.get("selo"):
        selo = f'<span class="selo{" estimativa" if dados.get("estimativa") else ""}">{R.texto(dados["selo"])}</span>'
    n = len(lst)
    return (f'<div class="gr gr-{NOME}" style="width:{_n(T.W)}mm"><div class="cartao">'
            f'<div class="co-h"><span class="co-t">{R.texto(titulo)}</span>{selo}</div>'
            f'<div class="co-n" style="grid-template-columns:repeat({n},minmax(0,1fr))">{tiles}</div>'
            f'<ul class="co-i">{"".join(itens)}</ul>'
            f'<p class="co-c"><b>{R.texto(rot_c)}:</b> {R.texto(cond)}</p></div></div>')
