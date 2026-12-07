"""Mapa de prazos: linha do tempo horizontal com marcos (losangos) e faixas de prazo (barras retas), em HTML."""
from datetime import date

from . import PT_MM, Tela, _n, esc, exigir_dict, exigir_itens, exigir_texto, tw
from . import _relatorio as R

NOME = "mapa_prazos"
PERGUNTA = "Quando cada prazo abre, fecha ou vence?"
DADO = ("inicio e fim (datas AAAA-MM-DD, o eixo vai de uma a outra), linhas[{rotulo, marcos[{data, texto, estado, lado?, id?}], "
        "faixa{de, ate, texto?, estado, lado?, id?}}] com estado 'encerrado', 'aberto' ou 'previsto'; lado = 'dir', 'esq' ou (so faixa) 'dentro'; hoje (data) e hoje_rotulo "
        "opcionais; legenda{estado: texto} opcional. 'texto' ja vem formatado; com 'id' de numeros.json vai em <span data-n>.")
EXEMPLO = {
    "inicio": "2026-08-01",
    "fim": "2027-02-01",
    "hoje": "2026-12-06",
    "hoje_rotulo": "hoje, 06/12/2026",
    "linhas": [
        {"rotulo": "Edital Alfa", "marcos": [{"data": "2026-08-17", "texto": "encerrou em 17/08/2026", "estado": "encerrado"}]},
        {"rotulo": "Programa Beta", "marcos": [{"data": "2026-09-28", "texto": "encerrou em 28/09/2026", "estado": "encerrado"}]},
        {"rotulo": "Linha de crédito Gama", "marcos": [{"data": "2026-12-31", "texto": "aprovação até 31/12/2026", "estado": "previsto"}]},
        {"rotulo": "Chamada Delta", "faixa": {"de": "2026-11-16", "ate": "2027-01-20", "texto": "inscrições até 20/01/2027",
                                               "estado": "aberto"}},
        {"rotulo": "Fluxo contínuo Épsilon", "faixa": {"de": "2026-08-01", "ate": "2027-02-01", "texto": "aberta, fluxo contínuo",
                                                       "estado": "aberto", "lado": "dentro"}},
    ],
}
FS_MM = R.CORPO_PT * PT_MM
MESES = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")
ESTADOS = {"encerrado": "encerrado", "aberto": "em aberto", "previsto": "previsto"}
LINHA_MM = 7.0


def css(fmt):
    return R.css_comum(NOME, fmt) + (
        ".gr-mapa_prazos .mp{display:grid;column-gap:0;}"
        ".gr-mapa_prazos .mp>*{min-height:%(h)smm;}"
        ".gr-mapa_prazos .mp-l{display:flex;align-items:center;font-size:%(c)spt;line-height:1.15;color:var(--c-texto);"
        "border-bottom:.5pt solid var(--c-fio);padding-right:3mm;}"
        ".gr-mapa_prazos .mp-t{position:relative;border-bottom:.5pt solid var(--c-fio);}"
        ".gr-mapa_prazos .mp-t u{position:absolute;top:0;bottom:0;border-left:.5pt solid var(--c-fio);}"
        ".gr-mapa_prazos .mp-t u.hj{border-left:.8pt solid var(--c-titulo);z-index:2;}"
        ".gr-mapa_prazos .mp-t i{position:absolute;top:50%%;height:3.8mm;margin-top:-1.9mm;z-index:1;}"
        ".gr-mapa_prazos .mp-t em{position:absolute;top:50%%;width:2.6mm;height:2.6mm;margin:-1.3mm 0 0 -1.3mm;"
        "transform:rotate(45deg);z-index:3;}"
        ".gr-mapa_prazos .mp-t b{position:absolute;top:50%%;transform:translateY(-50%%);white-space:nowrap;z-index:3;"
        "font-size:%(c)spt;font-weight:600;color:var(--c-texto);background:var(--c-branco);padding:0 .7mm;}"
        ".gr-mapa_prazos .mp-t b.dentro{background:none;color:var(--c-branco);line-height:1;font-size:9pt;}"
        ".gr-mapa_prazos .e-encerrado{background:%(forte)s;}"
        ".gr-mapa_prazos .e-aberto{background:var(--c-destaque);}"
        ".gr-mapa_prazos .e-previsto{background:var(--c-branco);border:.6pt solid var(--c-destaque);}"
        ".gr-mapa_prazos .mp-cab{border-bottom:0;}"
        ".gr-mapa_prazos .mp-cab b{font-weight:700;color:var(--c-titulo);background:none;padding:0;}"
        ".gr-mapa_prazos .mp-ax{border-bottom:0;min-height:4.6mm;}"
        ".gr-mapa_prazos .mp-ax b{top:1.2mm;transform:none;background:none;padding:0;font-size:%(m)spt;font-weight:400;"
        "color:var(--c-texto-pequeno);}"
        ".gr-mapa_prazos .mp-lg{display:flex;flex-wrap:wrap;gap:1mm 5mm;margin:1.4mm 0 0;}"
        ".gr-mapa_prazos .mp-lg span{display:inline-flex;align-items:center;gap:1.5mm;}"
        ".gr-mapa_prazos .mp-lg i{display:inline-block;width:3mm;height:3mm;}"
        % {"h": LINHA_MM, "c": R.CORPO_PT, "m": R.MIUDO_PT, "forte": R.NEUTRO_FORTE}
    )


def _data(v, onde):
    try:
        return date.fromisoformat(v)
    except (TypeError, ValueError):
        raise ValueError(f"{NOME}: {onde} deve ser uma data AAAA-MM-DD; veio {v!r}") from None


def _estado(v, onde):
    if v not in ESTADOS:
        raise ValueError(f"{NOME}: {onde} tem estado {v!r}; use {', '.join(ESTADOS)}")
    return v


def _lado(x, w, larg, trilho, forcado=None):
    """'dir' ou 'esq': de que lado do elemento o texto cabe dentro do trilho (x em mm; w = largura do elemento)."""
    if forcado in ("dir", "esq"):
        return forcado
    sobra_dir = trilho - (x + w) - 1.6
    sobra_esq = x - 1.6
    return "dir" if sobra_dir >= larg or sobra_dir >= sobra_esq else "esq"


def html(dados, fmt, largura_mm=None, **opts):
    """Linha do tempo horizontal: uma linha por item, marcos em losango, faixas de prazo em barra, marca de hoje opcional."""
    T = Tela(fmt, largura_mm)
    exigir_dict(dados, NOME)
    d0, d1 = _data(dados.get("inicio"), "inicio"), _data(dados.get("fim"), "fim")
    if d1 <= d0:
        raise ValueError(f"{NOME}: 'fim' deve ser depois de 'inicio'")
    P = lambda d: 100 * (d - d0).days / (d1 - d0).days
    linhas = exigir_itens(dados, "linhas", NOME)
    for i, l in enumerate(linhas, 1):
        if not isinstance(l, dict):
            raise ValueError(f"{NOME}: linha {i} deve ser um dict")
        exigir_texto(l.get("rotulo"), f"{NOME} linha {i}")
        if not l.get("marcos") and not l.get("faixa"):
            raise ValueError(f"{NOME}: linha {i} precisa de 'marcos' ou 'faixa'")
    lab = min(max(tw(l["rotulo"], FS_MM, 400) for l in linhas) + 5.5, T.W * 0.30)
    lab = max(lab, 24.0)
    trilho = T.W - lab
    if trilho < 40:
        raise ValueError(f"{NOME}: largura de {T.W:.0f} mm estreita demais para estes rotulos")

    # meses (linhas de grade e eixo)
    ticks, ano, mes = [], d0.year, d0.month
    while True:
        d = date(ano, mes, 1)
        if d >= d1:
            break
        if d >= d0:
            ticks.append((d, MESES[mes - 1] + (f"/{ano}" if mes == 1 else "")))
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    grade = "".join(f'<u style="left:{P(d):.2f}%"></u>' for d, _ in ticks)
    hoje = _data(dados["hoje"], "hoje") if dados.get("hoje") else None
    if hoje and not d0 <= hoje <= d1:
        raise ValueError(f"{NOME}: 'hoje' esta fora do eixo")
    linha_hoje = f'<u class="hj" style="left:{P(hoje):.2f}%"></u>' if hoje else ""
    usados = set()

    out = [f'<div class="gr gr-{NOME}" style="width:{_n(T.W)}mm"><div class="mp" '
           f'style="grid-template-columns:{lab:.2f}mm minmax(0,1fr)">']
    if hoje:
        rot = dados.get("hoje_rotulo") or f"hoje, {hoje.day:02d}/{hoje.month:02d}/{hoje.year}"
        x = P(hoje) / 100 * trilho
        lado = "left:calc(%.2f%% + 1.4mm)" % P(hoje) if x + tw(rot, FS_MM, 700) + 3 <= trilho else "right:calc(%.2f%% + 1.4mm)" % (100 - P(hoje))
        out.append(f'<span></span><div class="mp-t mp-cab" style="min-height:4.8mm">{linha_hoje}<b style="{lado}">{esc(rot)}</b></div>')
    for i, l in enumerate(linhas, 1):
        el = []
        fx = l.get("faixa")
        if fx:
            a, b = _data(fx.get("de"), f"linha {i} faixa de"), _data(fx.get("ate"), f"linha {i} faixa ate")
            est = _estado(fx.get("estado"), f"linha {i} faixa")
            if not d0 <= a <= b <= d1:
                raise ValueError(f"{NOME}: linha {i} tem faixa fora do eixo ou invertida")
            usados.add(est)
            x0, x1 = P(a) / 100 * trilho, P(b) / 100 * trilho
            el.append(f'<i class="e-{est}" style="left:{P(a):.2f}%;width:{max(P(b) - P(a), 0.5):.2f}%"></i>')
            if fx.get("texto"):
                lado = fx.get("lado") if fx.get("lado") == "dentro" else _lado(x0, x1 - x0, tw(fx["texto"], FS_MM, 600) + 1.4, trilho, fx.get("lado"))
                pos = {"dir": f"left:calc({P(b):.2f}% + 1.4mm)", "esq": f"right:calc({100 - P(a):.2f}% + 1.4mm)",
                       "dentro": f"left:calc({P(a):.2f}% + .6mm)"}[lado]
                el.append(f'<b class="{"dentro" if lado == "dentro" else ""}" style="{pos}">{R.valor(fx["texto"], fx.get("id"))}</b>')
        for m in l.get("marcos") or []:
            dt = _data(m.get("data"), f"linha {i} marco")
            est = _estado(m.get("estado"), f"linha {i} marco")
            if not d0 <= dt <= d1:
                raise ValueError(f"{NOME}: linha {i} tem marco fora do eixo")
            usados.add(est)
            x = P(dt) / 100 * trilho
            el.append(f'<em class="e-{est}" style="left:{P(dt):.2f}%"></em>')
            if m.get("texto"):
                lado = _lado(x, 1.8, tw(m["texto"], FS_MM, 600) + 1.4, trilho, m.get("lado"))
                pos = f"left:calc({P(dt):.2f}% + 2.6mm)" if lado == "dir" else f"right:calc({100 - P(dt):.2f}% + 2.6mm)"
                el.append(f'<b style="{pos}">{R.valor(m["texto"], m.get("id"))}</b>')
        out.append(f'<span class="mp-l">{R.texto(l["rotulo"])}</span><div class="mp-t">{grade}{linha_hoje}{"".join(el)}</div>')
    eixo = "".join(f'<b style="left:calc({P(d):.2f}% + 1mm)">{esc(r)}</b>' for d, r in ticks)
    out.append(f'<span></span><div class="mp-t mp-ax">{eixo}</div></div>')
    leg = dados.get("legenda") or {}
    itens = "".join(f'<span><i class="e-{e}"></i>{esc(leg.get(e, ESTADOS[e]))}</span>' for e in ESTADOS if e in usados)
    out.append(f'<div class="mp-lg miudo">{itens}</div></div>')
    return "".join(out)
