"""Ficha 14, numero grande com a prova ao lado: 1 numero por afirmacao; fio grosso no topo, fio fino entre linhas."""
import html as _h

from . import paleta

NOME = "numero_prova"
PERGUNTA = "O que prova?"
DADO = ("cabecalhos[2] e linhas[{valor, unidade, afirmacao, prova, conector?, valor2?, "
        "escala?{total, parte, rotulo}}]; a escala desenha 1 quadrado por unidade (ate 40), a parte na cor titulo do token.")
EXEMPLO = {
    "cabecalhos": ["O número", "O ponto forte, a prova e a medida"],
    "linhas": [
        {"valor": "2", "conector": "de", "valor2": "30", "unidade": "ferramentas",
         "afirmacao": "A assistente só age sozinha em 2 das 30 ferramentas.",
         "prova": "Dado pessoal e mascarado, medido no código.",
         "escala": {"total": 30, "parte": 2, "rotulo": "2 agem sem clique"}},
        {"valor": "480", "unidade": "códigos",
         "afirmacao": "O código do produto sai completo.",
         "prova": "Nenhum dos 480 códigos de conferência traz campo vazio."},
        {"valor": "11h", "unidade": "hora de corte",
         "afirmacao": "O prazo da liberação conta dias úteis e a hora de corte do canal.",
         "prova": "Teste antes e depois das 11h e na sexta após o corte."},
        {"valor": "40", "unidade": "bancos",
         "afirmacao": "A cópia dos bancos é testada, não só guardada.",
         "prova": "A restauração automática trouxe de volta os 40 bancos."},
    ],
}
FRAC_NUM = 0.30
RAZAO_UNIDADE = 0.46


def css(fmt):
    t, c, pt = paleta(fmt)
    return (
        ".np{border-collapse:collapse;table-layout:fixed;}"
        ".np th{padding:0 0 1.2mm;font-size:%(lg).4gpt;line-height:1.2;font-weight:600;letter-spacing:0.04em;"
        "text-transform:uppercase;color:%(tp)s;border-bottom:%(ft).4gpt solid %(ti)s;text-align:left;}"
        ".np th:first-child{text-align:right;padding-right:5mm;}"
        ".np td{padding:2.4mm 0;vertical-align:top;border-bottom:0.5pt solid %(fio)s;}"
        ".np td.np-n{text-align:right;padding-right:5mm;}"
        ".np-v{display:block;font-size:%(g).4gpt;line-height:1;font-weight:700;color:%(ti)s;white-space:nowrap;}"
        ".np-v u{text-decoration:none;font-weight:600;font-size:%(u).4g%%;padding:0 0.2em;}"
        ".np-u{display:block;margin-top:0.8mm;font-size:%(lg).4gpt;line-height:1.2;color:%(tp)s;}"
        ".np-a{display:block;font-size:%(co).4gpt;line-height:1.25;font-weight:700;color:%(tx)s;}"
        ".np-p{display:block;margin-top:0.8mm;font-size:%(lg).4gpt;line-height:1.3;color:%(tp)s;}"
        ".np-e{display:flex;align-items:center;gap:2.5mm;margin-top:1.4mm;font-size:%(lg).4gpt;line-height:1;color:%(tp)s;}"
        ".np-e svg{display:block;flex:none;}"
        # celular (so tela, o PDF nao muda): cada linha vira bloco, numero em cima e afirmacao embaixo
        "@media screen and (max-width:600px){"
        ".np,.np tbody,.np tr,.np td{display:block;width:auto!important;max-width:100%%;}"
        ".np col,.np colgroup{display:none;}"
        ".np thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);}"
        ".np tr{padding:2.4mm 0;border-bottom:0.5pt solid %(fio)s;}"
        ".np td{padding:0;border-bottom:0;}"
        ".np td.np-n{text-align:left;padding:0 0 1.4mm;}"
        ".np-e{flex-wrap:wrap;gap:1.4mm 2.5mm;}.np-e svg{max-width:100%%;height:auto;}}"
        % {"lg": pt["legenda"], "g": pt["numero_grande"], "co": pt["corpo"], "u": RAZAO_UNIDADE * 100, "tx": c["texto"],
           "ti": c["titulo"], "tp": c["texto_pequeno"], "fio": c["fio"], "ft": t["espacos"]["filete_titulo_pt"]["alvo"]}
    )


def _escala(esc, c, larg_mm):
    tot, parte = esc.get("total"), esc.get("parte")
    if not isinstance(tot, int) or not isinstance(parte, int) or not 0 < tot <= 40 or not 0 <= parte <= tot:
        raise ValueError("numero_prova: escala precisa de total (1 a 40) e parte (0 a total)")
    q = min(2.6, (larg_mm * 0.6) / (tot * 1.25))
    p = q * 0.25
    wtot = tot * (q + p) - p
    qs = "".join(f'<rect x="{i * (q + p):.3f}" y="0" width="{q:.3f}" height="{q:.3f}" '
                 f'fill="{c["titulo"] if i >= tot - parte else c["fio"]}"/>' for i in range(tot))
    svg = f'<svg width="{wtot:.4g}mm" height="{q:.3g}mm" viewBox="0 0 {wtot:.4g} {q:.3g}">{qs}</svg>'
    rot = f"<span>{_h.escape(esc['rotulo'])}</span>" if esc.get("rotulo") else ""
    return f'<div class="np-e">{svg}{rot}</div>'


def html(dados, fmt, largura_mm=None, **opts):
    t, c, pt = paleta(fmt)
    cab = (dados or {}).get("cabecalhos")
    linhas = (dados or {}).get("linhas")
    if not isinstance(cab, list) or len(cab) != 2:
        raise ValueError("numero_prova: 'cabecalhos' precisa de 2 itens")
    if not linhas:
        raise ValueError("numero_prova: 'linhas' vazio")
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    wn = w * FRAC_NUM
    e = _h.escape
    corpo = []
    for i, l in enumerate(linhas, 1):
        for k in ("valor", "afirmacao"):
            if not str(l.get(k, "")).strip():
                raise ValueError(f"numero_prova: linha {i} sem '{k}'")
        v = e(l["valor"])
        if l.get("conector"):
            if not str(l.get("valor2", "")).strip():
                raise ValueError(f"numero_prova: linha {i} tem conector sem 'valor2'")
            v += f'<u>{e(l["conector"])}</u>{e(l["valor2"])}'
        un = f'<span class="np-u">{e(l["unidade"])}</span>' if l.get("unidade") else ""
        pr = f'<span class="np-p">{e(l["prova"])}</span>' if l.get("prova") else ""
        es = _escala(l["escala"], c, w - wn) if l.get("escala") else ""
        corpo.append(f'<tr><td class="np-n"><span class="np-v">{v}</span>{un}</td>'
                     f'<td><span class="np-a">{e(l["afirmacao"])}</span>{pr}{es}</td></tr>')
    return (f'<table class="np" style="width:{w:.4g}mm"><colgroup><col style="width:{wn:.4g}mm"><col></colgroup>'
            f'<thead><tr><th>{e(cab[0])}</th><th>{e(cab[1])}</th></tr></thead><tbody>{"".join(corpo)}</tbody></table>')
