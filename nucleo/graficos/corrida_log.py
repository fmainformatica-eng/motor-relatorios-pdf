"""Corrida em escala logaritmica: itens de ordens de grandeza diferentes comparados a um heroi, barras retas em HTML."""
import math

from . import PT_MM, Tela, _n, esc, exigir_dict, exigir_itens, exigir_numero, exigir_texto, tw
from . import _relatorio as R

NOME = "corrida_log"
PERGUNTA = "Onde o herói fica diante de itens de ordens de grandeza diferentes?"
DADO = ("itens[{rotulo, valor>0, texto, id?}], heroi{rotulo, valor>0, texto, id?}, marcas[{valor, rotulo}] (2 a 7, crescentes; "
        "a primeira e a ultima fixam a escala logaritmica); nota? (texto, ou false para omitir). 'texto' e o valor ja "
        "formatado; com 'id' de numeros.json ele vai em <span data-n>.")
EXEMPLO = {
    "itens": [
        {"rotulo": "Programa Alfa", "valor": 18000000, "texto": "R$ 18 mi"},
        {"rotulo": "Programa Beta", "valor": 2400000, "texto": "R$ 2,4 mi"},
        {"rotulo": "Programa Gama", "valor": 230000, "texto": "R$ 230 mil"},
        {"rotulo": "Programa Delta", "valor": 15000, "texto": "R$ 15 mil"},
        {"rotulo": "Programa Épsilon", "valor": 1200, "texto": "R$ 1,2 mil"},
    ],
    "heroi": {"rotulo": "Projeto Exemplo", "valor": 84000, "texto": "R$ 84 mil"},
    "marcas": [
        {"valor": 1000, "rotulo": "R$ 1 mil"},
        {"valor": 10000, "rotulo": "R$ 10 mil"},
        {"valor": 100000, "rotulo": "R$ 100 mil"},
        {"valor": 1000000, "rotulo": "R$ 1 mi"},
        {"valor": 10000000, "rotulo": "R$ 10 mi"},
        {"valor": 100000000, "rotulo": "R$ 100 mi"},
    ],
}
FS_MM = R.CORPO_PT * PT_MM
GAP_MM = 2.4            # vao entre as colunas
PAD_MM = 13.0           # folga a direita: cabe o ultimo rotulo do eixo e o valor das barras longas
LINHA_MM = 5.6          # altura minima de uma linha


def css(fmt):
    return R.css_comum(NOME, fmt) + (
        ".gr-corrida_log .cl{display:grid;column-gap:%(gap)smm;}"
        ".gr-corrida_log .cl>*{min-height:%(h)smm;}"
        ".gr-corrida_log .cl-l{display:flex;align-items:center;justify-content:flex-end;text-align:right;"
        "font-size:%(c)spt;line-height:1.15;color:var(--c-texto);}"
        ".gr-corrida_log .cl-l.h{font-weight:700;color:var(--c-titulo);}"
        ".gr-corrida_log .cl-t{position:relative;}"
        ".gr-corrida_log .cl-t u{position:absolute;top:0;bottom:0;border-left:.5pt solid var(--c-fio);}"
        ".gr-corrida_log .cl-t u.ref{border-left:.6pt dashed var(--c-titulo);z-index:2;}"
        ".gr-corrida_log .cl-t i{position:absolute;left:0;top:1mm;bottom:1mm;background:%(neutro)s;z-index:1;}"
        ".gr-corrida_log .cl-t i.h{background:var(--c-destaque);}"
        ".gr-corrida_log .cl-t b{position:absolute;top:50%%;transform:translateY(-50%%);white-space:nowrap;z-index:3;"
        "font-size:%(c)spt;font-weight:700;color:var(--c-texto);padding:0 .7mm;background:var(--c-branco);}"
        ".gr-corrida_log .cl-t b.h{color:var(--c-titulo);}"
        ".gr-corrida_log .cl-t b.d{background:none;color:var(--c-branco);font-size:9pt;}"
        ".gr-corrida_log .cl-t b.d:not(.h){color:var(--c-texto);}"
        ".gr-corrida_log .cl-ax{min-height:4.6mm;}"
        ".gr-corrida_log .cl-ax b{top:1.2mm;transform:translateX(-50%%);background:none;padding:0;"
        "font-size:%(m)spt;font-weight:400;color:var(--c-texto-pequeno);}"
        ".gr-corrida_log .cl-n{margin:1.2mm 0 0;}"
        % {"gap": GAP_MM, "h": LINHA_MM, "c": R.CORPO_PT, "m": R.MIUDO_PT, "neutro": R.NEUTRO}
    )


def _marcas(dados):
    ms = exigir_itens(dados, "marcas", NOME, minimo=2, maximo=7)
    out = []
    for i, m in enumerate(ms, 1):
        if not isinstance(m, dict):
            raise ValueError(f"{NOME}: marca {i} deve ser um dict com valor e rotulo")
        v = exigir_numero(m.get("valor"), f"{NOME} marca {i}")
        if v <= 0:
            raise ValueError(f"{NOME}: marca {i} precisa de valor maior que zero (escala logaritmica)")
        if out and v <= out[-1][0]:
            raise ValueError(f"{NOME}: as marcas devem ser crescentes (marca {i}: {v} depois de {out[-1][0]})")
        out.append((v, exigir_texto(m.get("rotulo"), f"{NOME} marca {i}")))
    return out


def _linha(d, onde, lo, hi):
    if not isinstance(d, dict):
        raise ValueError(f"{NOME}: {onde} deve ser um dict com rotulo, valor e texto")
    rot = exigir_texto(d.get("rotulo"), f"{NOME} {onde}")
    v = exigir_numero(d.get("valor"), f"{NOME} {onde}")
    if not lo <= v <= hi:
        raise ValueError(f"{NOME}: {onde} tem valor {v} fora da escala ({lo} a {hi}); ajuste as marcas")
    return {"rotulo": rot, "valor": v, "texto": exigir_texto(d.get("texto"), f"{NOME} {onde} (texto)"), "id": d.get("id")}


def html(dados, fmt, largura_mm=None, **opts):
    """Corrida logaritmica: barras em HTML ordenadas do maior ao menor, herói em petróleo e uma linha tracejada de referência."""
    T = Tela(fmt, largura_mm)
    exigir_dict(dados, NOME)
    marcas = _marcas(dados)
    lo, hi = marcas[0][0], marcas[-1][0]
    itens = [_linha(d, f"item {i}", lo, hi) for i, d in enumerate(exigir_itens(dados, "itens", NOME), 1)]
    heroi = _linha(dados.get("heroi"), "heroi", lo, hi)
    heroi["h"] = True
    linhas = sorted(itens + [heroi], key=lambda r: -r["valor"])
    P = lambda v: 100 * math.log10(v / lo) / math.log10(hi / lo)

    lab = min(max(tw(r["rotulo"], FS_MM, 600) for r in linhas) + 1.5, T.W * 0.34)
    lab = max(lab, 22.0)
    trilho = T.W - lab - PAD_MM - 2 * GAP_MM
    if trilho < 30:
        raise ValueError(f"{NOME}: largura de {T.W:.0f} mm estreita demais para estes rotulos")
    grade = "".join(f'<u style="left:{P(v):.2f}%"></u>' for v, _ in marcas)
    ref = f'<u class="ref" style="left:{P(heroi["valor"]):.2f}%"></u>'
    out = [f'<div class="gr gr-{NOME}" style="width:{_n(T.W)}mm"><div class="cl" '
           f'style="grid-template-columns:{lab:.2f}mm minmax(0,1fr) {PAD_MM}mm">']
    for r in linhas:
        w = max(P(r["valor"]), 0.8)
        cls = " h" if r.get("h") else ""
        larg_txt = tw(r["texto"], FS_MM, 700) + 2.0
        dentro = w / 100 * trilho + 1.4 + larg_txt > trilho + PAD_MM * 0.7 and w / 100 * trilho > larg_txt + 2
        pos = f"right:calc({100 - w:.2f}% + 1mm)" if dentro else f"left:calc({w:.2f}% + .8mm)"
        out.append(f'<span class="cl-l{cls}">{R.texto(r["rotulo"])}</span><div class="cl-t">{grade}{ref}'
                   f'<i class="{cls.strip()}" style="width:{w:.2f}%"></i>'
                   f'<b class="{("d" if dentro else "") + cls}" style="{pos}">{R.valor(r["texto"], r["id"])}</b></div><span></span>')
    eixo = "".join(f'<b style="left:{P(v):.2f}%">{esc(rot)}</b>' for v, rot in marcas)
    out.append(f'<span></span><div class="cl-t cl-ax">{eixo}</div><span></span></div>')
    nota = dados.get("nota", "Escala logarítmica: a mesma distância vale a mesma razão entre os valores.")
    if nota:
        out.append(f'<p class="miudo cl-n">{R.texto(nota)}</p>')
    out.append("</div>")
    return "".join(out)
