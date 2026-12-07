"""Ficha 1, faixa de numeros: o heroi grande, 2 a 4 totais, sem caixa; espaco e fio fino separam."""
import html as _h

from . import paleta, tokens

NOME = "faixa_numeros"
PERGUNTA = "Quanto?"
DADO = ("2 a 4 totais; o primeiro e o heroi. Cada um: valor, legenda; opcionais prefixo (R$), "
        "sufixo (mil, meses), conector (de) com valor2.")
EXEMPLO = {"numeros": [
    {"prefixo": "R$", "valor": "4,2", "sufixo": "mil", "legenda": "por mês no conjunto das quatro ferramentas"},
    {"valor": "7,5", "sufixo": "meses", "legenda": "de trabalho medido na oficina"},
    {"valor": "3", "conector": "de", "valor2": "12", "legenda": "etapas sem passagem manual"},
    {"valor": "96", "sufixo": "%", "legenda": "das ordens fechadas no prazo"},
]}

RAZAO_UNIDADE = 0.46   # unidade a 46% do algarismo (MAPA-figuras, ficha 1)
RAZAO_HEROI = 1.4      # heroi = numero_grande x 1,4


def css(fmt):
    t, c, pt = paleta(fmt)
    g = pt["numero_grande"]
    return (
        ".fn{display:flex;align-items:flex-start;}"
        ".fn-i{flex:1 1 0;min-width:0;padding:0 4.5mm;border-left:0.5pt solid %(fio)s;}"
        ".fn-i:first-child{flex:1.45 1 0;padding-left:0;border-left:0;}"
        ".fn-i:last-child{padding-right:0;}"
        ".fn-n{font-weight:700;color:%(ti)s;line-height:1;white-space:nowrap;font-size:%(g).4gpt;}"
        ".fn-h .fn-n{font-size:%(gh).4gpt;}"
        ".fn-n u{text-decoration:none;font-weight:600;font-size:%(u)s%%;padding:0 0.2em;}"
        ".fn-l{margin:1.6mm 0 0;font-size:%(lg).4gpt;line-height:1.3;color:%(tp)s;max-width:46mm;}"
        # celular (so tela, o PDF nao muda): empilha, fio fino no topo de cada numero no lugar do fio lateral
        "@media screen and (max-width:600px){"
        ".fn{display:block;width:auto!important;max-width:100%%;}"
        ".fn-i,.fn-i:first-child,.fn-i:last-child{padding:3mm 0;border-left:0;border-top:0.5pt solid %(fio)s;}"
        ".fn-i:first-child{padding-top:0;border-top:0;}.fn-i:last-child{padding-bottom:0;}"
        ".fn-l{max-width:none;}}"
        % {"fio": c["fio"], "ti": c["titulo"], "tp": c["texto_pequeno"], "g": g, "gh": g * RAZAO_HEROI,
           "u": RAZAO_UNIDADE * 100, "lg": pt["legenda"]}
    )


def _um(n, i):
    for k in ("valor", "legenda"):
        if not str(n.get(k, "")).strip():
            raise ValueError(f"faixa_numeros: numero {i + 1} sem '{k}'")
    e = lambda x: _h.escape(str(x))
    s = ""
    if n.get("prefixo"):
        s += f"<u>{e(n['prefixo'])}</u>"
    s += e(n["valor"])
    if n.get("sufixo"):
        s += f"<u>{e(n['sufixo'])}</u>"
    if n.get("conector"):
        if not str(n.get("valor2", "")).strip():
            raise ValueError(f"faixa_numeros: numero {i + 1} tem conector sem 'valor2'")
        s += f"<u>{e(n['conector'])}</u>{e(n['valor2'])}"
    cls = "fn-i fn-h" if i == 0 else "fn-i"
    return f'<div class="{cls}"><div class="fn-n">{s}</div><p class="fn-l">{e(n["legenda"])}</p></div>'


def html(dados, fmt, largura_mm=None, **opts):
    t = tokens.carregar(fmt)
    nums = (dados or {}).get("numeros")
    if not isinstance(nums, list) or not 2 <= len(nums) <= 4:
        raise ValueError("faixa_numeros: 'numeros' precisa de 2 a 4 itens")
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    corpo = "".join(_um(n, i) for i, n in enumerate(nums))
    return f'<div class="fn" style="width:{w:.4g}mm">{corpo}</div>'
