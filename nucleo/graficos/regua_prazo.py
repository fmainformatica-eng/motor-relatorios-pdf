"""Ficha 9, regua de prazo: faixas (intervalo) e ponto sobre um unico eixo, uma escala para todas as linhas."""
import html as _h

from . import paleta

NOME = "regua_prazo"
PERGUNTA = "Em quanto tempo?"
DADO = ("unidade, escala{min,max,marcas[]} e linhas[{rotulo, faixa[min,max], ponto?, estimativa?, destaque?}]; "
        "estimativa ganha contorno vazado, destaque (uma linha) ganha a cor titulo do token.")
EXEMPLO = {
    "unidade": "dias",
    "escala": {"min": 0, "max": 40, "marcas": [0, 10, 20, 30, 40]},
    "linhas": [
        {"rotulo": "Pedido simples, peça em estoque", "faixa": [1, 4], "ponto": 2},
        {"rotulo": "Pedido com peça sob encomenda", "faixa": [6, 15], "ponto": 9, "destaque": True},
        {"rotulo": "Obra com projeto próprio", "faixa": [18, 38], "ponto": 27, "estimativa": True},
        {"rotulo": "Ampliação com licença", "faixa": [25, 40], "estimativa": True},
    ],
}
PT_MM = 25.4 / 72
LINHA_H = 6.4      # altura de uma linha (mm)
EIXO_H = 6.0       # altura do eixo (mm)
FRAC_ROTULO, FRAC_VALOR, GAP = 0.34, 0.20, 3.0
FRAC_ESTREITA = (0.40, 0.23)   # largura util abaixo de 130 mm (A5)


def _num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def css(fmt):
    t, c, pt = paleta(fmt)
    return (
        ".rp{display:grid;}"
        ".rp-l{display:grid;align-items:center;padding:0.6mm 0;border-bottom:0.5pt solid %(fio)s;}"
        ".rp-r{font-size:%(rd).4gpt;line-height:1.25;color:%(tx)s;padding-right:2mm;}"
        ".rp-d .rp-r{font-weight:700;color:%(ti)s;}"
        ".rp-v{font-size:%(lg).4gpt;line-height:1.2;color:%(tp)s;white-space:nowrap;text-align:right;}"
        ".rp-v b{font-weight:700;color:%(tx)s;}"
        ".rp-d .rp-v b{color:%(ti)s;}"
        ".rp svg{display:block;}"
        # celular (so tela, o PDF nao muda): cada linha empilha (rotulo e valor em cima, faixa embaixo, na largura toda);
        # o eixo usa a mesma largura das faixas, entao a escala continua unica
        "@media screen and (max-width:600px){"
        ".rp{width:auto!important;max-width:100%%;}"
        ".rp-l{grid-template-columns:minmax(0,1fr) auto!important;column-gap:3mm!important;min-height:0!important;"
        "height:auto!important;padding:1.2mm 0;}"
        ".rp-r{grid-column:1;grid-row:1;padding-right:0;}.rp-v{grid-column:2;grid-row:1;}"
        ".rp svg{grid-column:1 / -1;grid-row:2;width:100%%;max-width:calc(var(--wp) * 1.5);height:auto;margin-top:1mm;}"
        ".rp-l:last-child{grid-template-columns:minmax(0,1fr)!important;padding:0;}"
        ".rp-l:last-child>div:first-child{display:none;}"
        ".rp-l:last-child svg{grid-row:1;margin-top:0;}"
        ".rp-l:last-child .rp-v{grid-column:1;grid-row:2;text-align:left;}}"
        % {"fio": c["fio"], "tx": c["texto"], "ti": c["titulo"], "tp": c["texto_pequeno"],
           "rd": pt["rotulo_desenho"], "lg": pt["legenda"]}
    )


def _validar(d):
    esc = (d or {}).get("escala") or {}
    if "min" not in esc or "max" not in esc or esc["max"] <= esc["min"]:
        raise ValueError("regua_prazo: 'escala' precisa de min e max, com max maior que min")
    linhas = d.get("linhas")
    if not linhas:
        raise ValueError("regua_prazo: 'linhas' vazio")
    if sum(1 for l in linhas if l.get("destaque")) > 1:
        raise ValueError("regua_prazo: so uma linha pode ser destaque (uma cor para o dado)")
    for i, l in enumerate(linhas, 1):
        f = l.get("faixa")
        if not l.get("rotulo") or not f or len(f) != 2 or f[0] > f[1]:
            raise ValueError(f"regua_prazo: linha {i} precisa de rotulo e faixa [min, max]")
        for v in list(f) + ([l["ponto"]] if "ponto" in l else []):
            if not esc["min"] <= v <= esc["max"]:
                raise ValueError(f"regua_prazo: linha {i} tem valor {v} fora da escala")
        if "ponto" in l and not f[0] <= l["ponto"] <= f[1]:
            raise ValueError(f"regua_prazo: linha {i} tem ponto fora da faixa")
    return esc, linhas


def html(dados, fmt, largura_mm=None, **opts):
    t, c, pt = paleta(fmt)
    esc, linhas = _validar(dados)
    un = _h.escape(str(dados.get("unidade", "")))
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    fr, fv = FRAC_ESTREITA if w < 130 else (FRAC_ROTULO, FRAC_VALOR)
    wr, wv = w * fr, w * fv
    wp = w - wr - wv - 2 * GAP
    lo, hi = esc["min"], esc["max"]
    X = lambda v: (v - lo) / (hi - lo) * wp
    cols = f"{wr:.4g}mm {wp:.4g}mm {wv:.4g}mm"
    gap = f"column-gap:{GAP}mm;"
    out = [f'<div class="rp" style="width:{w:.4g}mm;--wp:{wp:.4g}mm">']
    for l in linhas:
        a, b = l["faixa"]
        dest, est = bool(l.get("destaque")), bool(l.get("estimativa"))
        cor = c["titulo"] if dest else c["texto_pequeno"]
        cy, bh = LINHA_H / 2, 2.4
        x0, x1 = X(a), max(X(b), X(a) + 0.8)
        if est:  # estimativa: so contorno vazado
            faixa = (f'<rect x="{x0:.3f}" y="{cy - bh / 2:.3f}" width="{x1 - x0:.3f}" height="{bh}" rx="0.4" '
                     f'fill="none" stroke="{cor}" stroke-width="0.3"/>')
        else:
            faixa = (f'<rect x="{x0:.3f}" y="{cy - bh / 2:.3f}" width="{x1 - x0:.3f}" height="{bh}" rx="0.4" '
                     f'fill="{cor}" fill-opacity="0.32"/>')
        ponto = ""
        if "ponto" in l:
            fill = c["branco"] if est else cor
            ponto = (f'<circle cx="{X(l["ponto"]):.3f}" cy="{cy}" r="1.25" fill="{fill}" '
                     f'stroke="{cor}" stroke-width="0.3"/>')
        txt = f'{_num(a)} a {_num(b)} {un}'.strip()
        if "ponto" in l:
            txt = f'<b>{_num(l["ponto"])}</b> ({txt})'
        else:
            txt = f'<b>{_num(a)} a {_num(b)}</b> {un}'.strip()
        out.append(
            f'<div class="rp-l{" rp-d" if dest else ""}" style="grid-template-columns:{cols};{gap}min-height:{LINHA_H}mm">'
            f'<div class="rp-r">{_h.escape(l["rotulo"])}{" (estimativa)" if est else ""}</div>'
            f'<svg width="{wp:.4g}mm" height="{LINHA_H}mm" viewBox="0 0 {wp:.4g} {LINHA_H}">{faixa}{ponto}</svg>'
            f'<div class="rp-v">{txt}</div></div>')
    # eixo unico
    marcas = esc.get("marcas") or [lo, hi]
    fs = pt["legenda"] * PT_MM
    eixo = [f'<line x1="0" y1="0.6" x2="{wp:.4g}" y2="0.6" stroke="{c["texto_pequeno"]}" stroke-width="0.25"/>']
    for m in marcas:
        x = X(m)
        anc = "start" if m == lo else ("end" if m == hi else "middle")
        rot = _num(m)
        eixo.append(f'<line x1="{x:.3f}" y1="0.6" x2="{x:.3f}" y2="1.8" stroke="{c["texto_pequeno"]}" stroke-width="0.25"/>'
                    f'<text x="{x:.3f}" y="{1.8 + fs * 1.05:.3f}" text-anchor="{anc}" font-family="Open Sans" '
                    f'font-size="{fs:.3f}" fill="{c["texto_pequeno"]}">{rot}</text>')
    out.append(f'<div class="rp-l" style="grid-template-columns:{cols};{gap}border:0;height:{EIXO_H}mm;align-items:start">'
               f'<div></div><svg width="{wp:.4g}mm" height="{EIXO_H}mm" viewBox="0 0 {wp:.4g} {EIXO_H}">{"".join(eixo)}</svg>'
               f'<div class="rp-v">{un}</div></div>')
    out.append("</div>")
    return "".join(out)
