"""Ficha 11, cadeia em colunas ligadas por fios: o que liga a que (regra, codigo, teste), como tabela de fios."""
import html as _h

from . import paleta

NOME = "cadeia_fios"
PERGUNTA = "O que liga a que?"
DADO = ("cabecalhos[] com 2 a 4 colunas e linhas[[celula,...]]; celula = texto ou {titulo, detalhe}; "
        "destaque (indice da coluna, opcional) ganha a cor titulo do token.")
EXEMPLO = {
    "cabecalhos": ["Regra", "Código", "Teste"],
    "destaque": 2,
    "linhas": [
        [{"titulo": "Pedido sem endereço", "detalhe": "cadastro incompleto não entra na fila"},
         {"titulo": "O gerador recusa", "detalhe": "a nota não sai sem o campo"},
         {"titulo": "4 casos de recusa", "detalhe": "campo vazio, inválido, antigo e repetido"}],
        [{"titulo": "Corte às 14 horas", "detalhe": "decisão de 11/03"},
         {"titulo": "O prazo muda na hora do corte", "detalhe": "do cálculo do pedido"},
         {"titulo": "Teste das 3 situações", "detalhe": "antes, no corte e depois"}],
        [{"titulo": "Contato sem retorno", "detalhe": "regra de 02/04"},
         {"titulo": "Outro perfil recebe a tarefa", "detalhe": "é avisado ao anterior"},
         {"titulo": "Teste dos 2 lados", "detalhe": "quem perde e quem recebe"}],
    ],
}


def css(fmt):
    t, c, pt = paleta(fmt)
    return (
        ".cf{border-collapse:collapse;table-layout:fixed;}"
        ".cf th{padding:1.4mm 0 1.2mm;font-size:%(lg).4gpt;line-height:1.2;font-weight:600;letter-spacing:0.04em;"
        "text-transform:uppercase;color:%(tp)s;border-top:%(ft).4gpt solid %(ti)s;border-bottom:0.5pt solid %(fio)s;}"
        ".cf td{padding:1.8mm 2mm 1.8mm 0;vertical-align:top;border-bottom:0.5pt solid %(fio)s;}"
        ".cf .cf-s{padding:1.8mm 0 0;vertical-align:middle;text-align:center;}"
        ".cf-s svg{display:block;margin:0 auto;}"
        ".cf-t{display:block;font-size:%(rd).4gpt;line-height:1.25;font-weight:600;color:%(tx)s;}"
        ".cf-x{display:block;margin-top:0.5mm;font-size:%(lg).4gpt;line-height:1.25;color:%(tp)s;}"
        ".cf .cf-d .cf-t{color:%(ti)s;font-weight:700;}"
        # celular (so tela, o PDF nao muda): cada linha vira uma pilha (regra, seta para baixo, codigo, ...);
        # o cabecalho da coluna passa para cima de cada celula
        "@media screen and (max-width:600px){"
        ".cf,.cf tbody,.cf tr,.cf td{display:block;}"
        ".cf{width:auto!important;max-width:100%%;border-top:%(ft).4gpt solid %(ti)s;}"
        ".cf colgroup,.cf thead{display:none;}"
        ".cf tr{padding:2mm 0 1.4mm;border-bottom:0.5pt solid %(fio)s;}"
        ".cf td,.cf .cf-s{padding:0;border-bottom:0;text-align:left;}"
        ".cf td[data-c]::before{content:attr(data-c);display:block;margin-bottom:0.3mm;font-size:%(lg).4gpt;"
        "line-height:1.2;font-weight:600;letter-spacing:0.04em;text-transform:uppercase;color:%(tp)s;}"
        ".cf-s svg{margin:2mm 0;transform:rotate(90deg);}}"
        % {"lg": pt["legenda"], "rd": pt["rotulo_desenho"], "tp": c["texto_pequeno"], "ti": c["titulo"],
           "tx": c["texto"], "fio": c["fio"], "ft": t["espacos"]["filete_titulo_pt"]["alvo"]}
    )


def _seta(cor):
    return (f'<svg width="6mm" height="3mm" viewBox="0 0 6 3"><line x1="0.3" y1="1.5" x2="5.2" y2="1.5" '
            f'stroke="{cor}" stroke-width="0.3"/><path d="M4.2 0.5 L5.7 1.5 L4.2 2.5" fill="none" stroke="{cor}" '
            f'stroke-width="0.3"/></svg>')


def _cel(x):
    if isinstance(x, str):
        return {"titulo": x}
    if isinstance(x, dict) and str(x.get("titulo", "")).strip():
        return x
    raise ValueError("cadeia_fios: celula precisa de texto ou {titulo, detalhe}")


def html(dados, fmt, largura_mm=None, **opts):
    t, c, pt = paleta(fmt)
    cab = (dados or {}).get("cabecalhos")
    linhas = (dados or {}).get("linhas")
    if not isinstance(cab, list) or not 2 <= len(cab) <= 4:
        raise ValueError("cadeia_fios: 'cabecalhos' precisa de 2 a 4 colunas")
    if not linhas:
        raise ValueError("cadeia_fios: 'linhas' vazio")
    n = len(cab)
    dest = dados.get("destaque")
    w = float(largura_mm or t["largura_util_mm"]["alvo"])
    seta_w = 8.0
    cw = (w - seta_w * (n - 1)) / n
    e = _h.escape
    seta = _seta(c["texto_pequeno"])
    cg = "".join(f'<col style="width:{cw:.4g}mm">' + (f'<col style="width:{seta_w}mm">' if i < n - 1 else "") for i in range(n))
    th = "".join(f'<th>{e(h)}</th>' + ('<th></th>' if i < n - 1 else "") for i, h in enumerate(cab))
    corpo = []
    for r, lin in enumerate(linhas, 1):
        if len(lin) != n:
            raise ValueError(f"cadeia_fios: linha {r} tem {len(lin)} celulas, esperado {n}")
        tds = []
        for i, x in enumerate(lin):
            x = _cel(x)
            det = f'<span class="cf-x">{e(x["detalhe"])}</span>' if x.get("detalhe") else ""
            tds.append(f'<td class="{"cf-d" if dest == i else ""}" data-c="{e(cab[i])}"><span class="cf-t">{e(x["titulo"])}</span>{det}</td>')
            if i < n - 1:
                tds.append(f'<td class="cf-s">{seta}</td>')
        corpo.append("<tr>" + "".join(tds) + "</tr>")
    return (f'<table class="cf" style="width:{w:.4g}mm"><colgroup>{cg}</colgroup>'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(corpo)}</tbody></table>')
