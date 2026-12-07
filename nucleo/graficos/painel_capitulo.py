"""Ficha 26, painel de capitulo: fundo marinho, numero grande, titulo e indice; a unica peca com fundo cheio por folha."""
import html as _h

from . import paleta

NOME = "painel_capitulo"
PERGUNTA = "Onde estou?"
DADO = "numero, rotulo (ex.: Capítulo), titulo e itens[{numero?, titulo, folha?}] (0 a 6); altura_mm opcional."
EXEMPLO = {
    "numero": "3",
    "rotulo": "Capítulo",
    "titulo": "Como o pedido anda da loja até a entrega",
    "itens": [
        {"numero": "3.1", "titulo": "O pedido nasce", "folha": "12"},
        {"numero": "3.2", "titulo": "O prazo se decide", "folha": "14"},
        {"numero": "3.3", "titulo": "A entrega fecha", "folha": "17"},
    ],
}
NUM_PT = {"a4": 96, "a5": 80}   # abertura_numero do A5 e 110 pt (pagina inteira); aqui o painel e um bloco da folha
ALTURA_MM = {"a4": 70, "a5": 56}


def _rgba(hexa, a):
    h = hexa.lstrip("#")
    return "rgba(%d,%d,%d,%s)" % (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def css(fmt):
    t, c, pt = paleta(fmt)
    return (
        ".pc{display:flex;align-items:center;gap:7mm;padding:4mm 8mm;background:%(ti)s;color:%(br)s;break-inside:avoid;}"
        ".pc-n{flex:none;font-size:%(num)spt;line-height:0.8;font-weight:700;color:%(br)s;}"
        ".pc-c{flex:1;min-width:0;border-left:0.5pt solid %(lin)s;padding-left:7mm;}"
        ".pc-r{margin:0 0 1.6mm;font-size:%(lg).4gpt;line-height:1.2;font-weight:600;letter-spacing:0.12em;"
        "text-transform:uppercase;color:%(ro)s;}"
        ".pc-t{margin:0 0 3mm;font-size:%(ma).4gpt;line-height:1.15;font-weight:700;color:%(br)s;text-wrap:balance;}"
        ".pc-i{display:flex;gap:3mm;padding:1.1mm 0;border-top:0.5pt solid %(lin)s;font-size:%(lg).4gpt;line-height:1.25;"
        "color:%(tx)s;}"
        ".pc-i b{flex:none;width:7mm;font-weight:700;color:%(ro)s;}"
        ".pc-i span{flex:1;}.pc-i i{flex:none;font-style:normal;color:%(ro)s;}"
        % {"ti": c["titulo"], "br": c["branco"], "tx": c["sobre_escuro_texto"], "ro": c["sobre_escuro_rotulo"],
           "lin": _rgba(c["branco"], 0.3), "num": "%d" % NUM_PT[t["formato"]], 
           "ma": pt["manchete"] * (1 if t["formato"] == "a4" else 0.82), "lg": pt["cartao_titulo"]}
    )


def html(dados, fmt, largura_mm=None, altura_mm=None, **opts):
    t, c, pt = paleta(fmt)
    d = dados or {}
    for k in ("numero", "titulo"):
        if not str(d.get(k, "")).strip():
            raise ValueError(f"painel_capitulo: falta '{k}'")
    itens = d.get("itens") or []
    if len(itens) > 6:
        raise ValueError("painel_capitulo: no maximo 6 itens")
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    h = float(altura_mm or ALTURA_MM[t["formato"]])
    e = _h.escape
    num = e(d["numero"])
    esc = ' style="font-size:%.4gpt"' % (NUM_PT[t["formato"]] * 0.7) if len(str(d["numero"])) > 1 else ""
    li = ""
    for it in itens:
        if not str(it.get("titulo", "")).strip():
            raise ValueError("painel_capitulo: item sem titulo")
        li += (f'<div class="pc-i"><b>{e(it.get("numero", ""))}</b><span>{e(it["titulo"])}</span>'
               f'<i>{e(it.get("folha", ""))}</i></div>')
    rot = f'<p class="pc-r">{e(d["rotulo"])}</p>' if d.get("rotulo") else ""
    return (f'<div class="pc" style="width:100%;max-width:{w:.4g}mm;min-height:{h:.4g}mm"><div class="pc-n"{esc}>{num}</div>'
            f'<div class="pc-c">{rot}<p class="pc-t">{e(d["titulo"])}</p>{li}</div></div>')
