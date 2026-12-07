"""Ficha 10, trilho de estacoes: a ordem em que acontece, 4 a 6 passos, so 1 disco cheio (o passo que o sistema decide)."""
import html as _h

from . import paleta, tokens

NOME = "trilho_estacoes"
PERGUNTA = "Em que ordem acontece?"
DADO = ("passos[{rotulo, detalhe?}] de 3 a 6 e decide (indice do unico passo que o sistema decide, opcional); "
        "marca (texto curto sob o disco cheio, opcional).")
EXEMPLO = {
    "decide": 2,
    "marca": "o sistema decide",
    "passos": [
        {"rotulo": "Pedido chega", "detalhe": "cadastro completo"},
        {"rotulo": "Prazo conferido", "detalhe": "estoque e agenda"},
        {"rotulo": "Rota escolhida", "detalhe": "a mais curta que cumpre o prazo"},
        {"rotulo": "Entrega", "detalhe": "com aviso ao cliente"},
        {"rotulo": "Baixa", "detalhe": "estoque e financeiro"},
    ],
}
DISCO_MM = 6.0


def css(fmt):
    t, c, pt = paleta(fmt)
    r = DISCO_MM / 2
    return (
        ".te{display:grid;}"
        ".te-p{position:relative;text-align:center;padding:0 1mm;}"
        ".te-p::before{content:'';position:absolute;top:%(r).4gmm;left:0;right:0;border-top:0.8pt solid %(tp)s;}"
        ".te-p:first-child::before{left:50%%;}.te-p:last-child::before{right:50%%;}"
        ".te-d{position:relative;z-index:1;display:flex;align-items:center;justify-content:center;margin:0 auto;"
        "width:%(d).4gmm;height:%(d).4gmm;border-radius:50%%;background:%(br)s;border:0.8pt solid %(tp)s;"
        "font-size:%(rd).4gpt;font-weight:700;line-height:1;color:%(tp)s;}"
        ".te-c .te-d{background:%(ti)s;border-color:%(ti)s;color:%(br)s;}"
        ".te-r{margin:1.8mm 0 0;font-size:%(rd).4gpt;line-height:1.2;font-weight:600;color:%(tx)s;}"
        ".te-c .te-r{color:%(ti)s;font-weight:700;}"
        ".te-t{margin:0.8mm 0 0;font-size:%(lg).4gpt;line-height:1.25;color:%(tp)s;}"
        ".te-m{margin:1mm 0 0;font-size:%(lg).4gpt;line-height:1.2;font-weight:600;color:%(ti)s;}"
        # celular (so tela, o PDF nao muda): trilho vertical, disco a esquerda e texto a direita
        "@media screen and (max-width:600px){"
        ".te{display:block;width:auto!important;max-width:100%%;}"
        ".te-p{display:grid;grid-template-columns:%(d).4gmm 1fr;column-gap:3mm;text-align:left;padding:0 0 3.5mm;}"
        ".te-p:last-child{padding-bottom:0;}"
        ".te-p::before{top:%(r).4gmm;bottom:-3.5mm;left:%(r).4gmm;right:auto;border-top:0;border-left:0.8pt solid %(tp)s;}"
        ".te-p:first-child::before{left:%(r).4gmm;}.te-p:last-child::before{display:none;}"
        ".te-d{grid-column:1;grid-row:1 / span 3;margin:0;align-self:start;}"
        ".te-r,.te-t,.te-m{grid-column:2;}.te-r{margin-top:0.9mm;}}"
        % {"r": r, "d": DISCO_MM, "tp": c["texto_pequeno"], "br": c["branco"], "ti": c["titulo"], "tx": c["texto"],
           "rd": pt["rotulo_desenho"], "lg": pt["legenda"]}
    )


def html(dados, fmt, largura_mm=None, **opts):
    t = tokens.carregar(fmt)
    passos = (dados or {}).get("passos")
    if not isinstance(passos, list) or not 3 <= len(passos) <= 6:
        raise ValueError("trilho_estacoes: 'passos' precisa de 3 a 6 itens")
    dec = dados.get("decide")
    if dec is not None and not (isinstance(dec, int) and 0 <= dec < len(passos)):
        raise ValueError("trilho_estacoes: 'decide' fora dos passos")
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    e = _h.escape
    cel = []
    for i, p in enumerate(passos):
        if not str(p.get("rotulo", "")).strip():
            raise ValueError(f"trilho_estacoes: passo {i + 1} sem rotulo")
        det = f'<p class="te-t">{e(p["detalhe"])}</p>' if p.get("detalhe") else ""
        mar = f'<p class="te-m">{e(dados["marca"])}</p>' if dec == i and dados.get("marca") else ""
        cel.append(f'<div class="te-p{" te-c" if dec == i else ""}"><div class="te-d">{i + 1}</div>'
                   f'<p class="te-r">{e(p["rotulo"])}</p>{det}{mar}</div>')
    return (f'<div class="te" style="width:{w:.4g}mm;grid-template-columns:repeat({len(passos)},1fr)">'
            + "".join(cel) + "</div>")
