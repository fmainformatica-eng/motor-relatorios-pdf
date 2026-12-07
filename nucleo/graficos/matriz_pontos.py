"""Ficha 13, matriz de pontos: quem cobre o que, 3 estados, so fios horizontais, totais no pe."""
import html as _h

from . import paleta

NOME = "matriz_pontos"
PERGUNTA = "Quem cobre o quê?"
DADO = ("colunas[] (2 a 8), grupos[{titulo?, linhas[{rotulo, estados[]}]}] com estado 'inteira', 'parte' ou 'nao'; "
        "legenda[3] e total_rotulo opcionais; os totais contam as 'inteira' por coluna.")
EXEMPLO = {
    "colunas": ["Alfa", "Beta", "Gama", "Delta", "Épsilon", "Zeta"],
    "legenda": ["inteira", "em parte", "não encontrada"],
    "total_rotulo": "funções inteiras",
    "grupos": [
        {"titulo": "Nenhuma aparece inteira em dois fornecedores", "linhas": [
            {"rotulo": "Pendências do pedido", "estados": ["parte", "nao", "parte", "nao", "nao", "nao"]},
            {"rotulo": "Preço por montador", "estados": ["nao", "nao", "nao", "parte", "nao", "nao"]},
            {"rotulo": "Fila de eventos", "estados": ["nao", "parte", "nao", "nao", "nao", "parte"]},
        ]},
        {"titulo": "As outras", "linhas": [
            {"rotulo": "Código comercial automático", "estados": ["inteira", "nao", "parte", "nao", "nao", "nao"]},
            {"rotulo": "Prazo da liberação em dias úteis", "estados": ["parte", "inteira", "nao", "nao", "nao", "nao"]},
            {"rotulo": "Portal de handoff", "estados": ["inteira", "parte", "nao", "nao", "parte", "nao"]},
            {"rotulo": "Consolidação de frete", "estados": ["nao", "inteira", "nao", "nao", "nao", "nao"]},
        ]},
    ],
}
CEL_MM = 4.4
COL_MM = {"a4": 13.0, "a5": 11.0}
ESTADOS = ("inteira", "parte", "nao")


def css(fmt):
    t, c, pt = paleta(fmt)
    return (
        ".mp{border-collapse:collapse;table-layout:fixed;}"
        ".mp th{font-size:%(lg).4gpt;line-height:1.15;font-weight:600;color:%(tx)s;text-align:center;"
        "padding:0 0.3mm 1.2mm;vertical-align:bottom;border-bottom:%(ft).4gpt solid %(ti)s;overflow-wrap:anywhere;}"
        ".mp th.mp-r{text-align:left;padding-left:0;}"
        ".mp td{padding:0.9mm 0;border-bottom:0.5pt solid %(fio)s;text-align:center;vertical-align:middle;}"
        ".mp td.mp-r{text-align:left;font-size:%(rd).4gpt;line-height:1.2;color:%(tx)s;padding-right:2mm;}"
        ".mp td svg{display:block;margin:0 auto;}"
        ".mp .mp-g td{padding:2.2mm 0 0.6mm;font-size:%(lg).4gpt;font-weight:600;letter-spacing:0.04em;"
        "text-transform:uppercase;color:%(tp)s;text-align:left;border-bottom:0;}"
        ".mp .mp-t td{border-bottom:0;border-top:%(ft).4gpt solid %(ti)s;font-size:%(nc).4gpt;font-weight:700;"
        "line-height:1.1;color:%(tp)s;padding-top:1.2mm;}"
        ".mp .mp-t td.mp-r{font-size:%(rd).4gpt;font-weight:600;line-height:1.2;color:%(tx)s;}"
        ".mp .mp-t td.mp-m{color:%(ti)s;}"
        ".mp-lg{display:flex;gap:5mm;margin:0 0 2mm;font-size:%(lg).4gpt;line-height:1;color:%(tp)s;}"
        ".mp-lg span{display:inline-flex;align-items:center;gap:1.3mm;}"
        # celular (so tela, o PDF nao muda): tabela fluida, colunas de pontos estreitas com o titulo em pe,
        # a coluna do rotulo fica com o resto da largura
        "@media screen and (max-width:600px){"
        ".mp-w{width:auto!important;max-width:100%%;}.mp{width:100%%!important;}"
        ".mp col{width:7mm!important;}.mp col:first-child{width:auto!important;}"
        ".mp-lg{flex-wrap:wrap;gap:1mm 4mm;}"
        ".mp .mp-h{display:inline-block;writing-mode:vertical-rl;transform:rotate(180deg);white-space:nowrap;}}"
        % {"lg": pt["legenda"], "rd": pt["rotulo_desenho"], "nc": pt["cartao_titulo"] + 2, "tx": c["texto"],
           "ti": c["titulo"], "tp": c["texto_pequeno"], "fio": c["fio"], "ft": t["espacos"]["filete_titulo_pt"]["alvo"]}
    )


def _ponto(estado, c, r=1.55):
    s = CEL_MM
    m = s / 2
    if estado == "inteira":
        g = f'<circle cx="{m}" cy="{m}" r="{r}" fill="{c["titulo"]}"/>'
    elif estado == "parte":
        g = (f'<circle cx="{m}" cy="{m}" r="{r - 0.15}" fill="none" stroke="{c["texto_pequeno"]}" stroke-width="0.3"/>'
             f'<path d="M{m} {m - r + 0.15} A{r - 0.15} {r - 0.15} 0 0 0 {m} {m + r - 0.15} Z" fill="{c["texto_pequeno"]}"/>')
    else:
        g = f'<circle cx="{m}" cy="{m}" r="0.45" fill="{c["texto_pequeno"]}" fill-opacity="0.55"/>'
    return f'<svg width="{s}mm" height="{s}mm" viewBox="0 0 {s} {s}">{g}</svg>'


def html(dados, fmt, largura_mm=None, **opts):
    t, c, pt = paleta(fmt)
    cols = (dados or {}).get("colunas")
    grupos = (dados or {}).get("grupos")
    if not isinstance(cols, list) or not 2 <= len(cols) <= 8:
        raise ValueError("matriz_pontos: 'colunas' precisa de 2 a 8 itens")
    if not grupos:
        raise ValueError("matriz_pontos: 'grupos' vazio")
    n = len(cols)
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    cw = min(COL_MM[t["formato"]], (w * 0.62) / n)
    e = _h.escape
    leg = dados.get("legenda") or ["inteira", "em parte", "não encontrada"]
    lg = ('<div class="mp-lg">' + "".join(f"<span>{_ponto(s, c, 1.55).replace(str(CEL_MM) + 'mm', '3.2mm')}{e(x)}</span>"
                                          for s, x in zip(ESTADOS, leg)) + "</div>")
    cg = f'<col style="width:{w - n * cw:.4g}mm">' + f'<col style="width:{cw:.4g}mm">' * n
    th = '<th class="mp-r"></th>' + "".join(f'<th><span class="mp-h">{e(x)}</span></th>' for x in cols)
    corpo, tot = [], [0] * n
    for g in grupos:
        if g.get("titulo"):
            corpo.append(f'<tr class="mp-g"><td colspan="{n + 1}">{e(g["titulo"])}</td></tr>')
        for lin in g.get("linhas", []):
            est = lin.get("estados", [])
            if len(est) != n or any(s not in ESTADOS for s in est):
                raise ValueError(f"matriz_pontos: linha '{lin.get('rotulo', '?')}' precisa de {n} estados entre {ESTADOS}")
            tot = [a + (s == "inteira") for a, s in zip(tot, est)]
            corpo.append(f'<tr><td class="mp-r">{e(lin["rotulo"])}</td>' + "".join(f"<td>{_ponto(s, c)}</td>" for s in est) + "</tr>")
    mx = max(tot)
    foot = (f'<tr class="mp-t"><td class="mp-r">{e(dados.get("total_rotulo", "inteiras por coluna"))}</td>'
            + "".join(f'<td class="{"mp-m" if v == mx and mx > 0 else ""}">{v}</td>' for v in tot) + "</tr>")
    return (f'<div class="mp-w" style="width:{w:.4g}mm">{lg}<table class="mp" style="width:{w:.4g}mm"><colgroup>{cg}</colgroup>'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(corpo)}{foot}</tbody></table></div>')
