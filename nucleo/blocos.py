"""Blocos de documento: CSS dos componentes e uma funcao por bloco que devolve HTML escapado.

Marcacao de texto (escapada antes): ^1^ vira sup, **x** vira negrito. Todo o resto e texto puro.
Medidas vem das variaveis que tokens.css() publica (--pt-*, --mm-*, --c-*); --vao e ajustavel pelo montar.
"""
import html as _h
import re
from pathlib import Path

CSS = """
:root{--vao:var(--mm-vao-entre-blocos);}
b,strong{font-weight:700;}
h1{margin-top:0;}
h2{margin:var(--vao) 0 var(--mm-paragrafo-abaixo);}
.b{margin:0 0 var(--vao);break-inside:avoid;}
.ant{margin:0 0 2mm;font-size:var(--pt-legenda);line-height:var(--ent-legenda);color:var(--c-texto-pequeno);}
.lead{font-size:calc(var(--pt-corpo)*1.12);line-height:1.45;margin:0 0 var(--vao);break-inside:avoid;}
p.texto{margin:0 0 var(--vao);break-inside:avoid;}
/* pergunta e fecho (v11 p06): italico cinza acima da manchete; frase de fecho com filete de 11 mm */
p.perg{margin:0 0 2mm;font-size:var(--pt-corpo);line-height:1.3;font-style:italic;color:var(--c-texto-pequeno);break-after:avoid;}
p.fecho{position:relative;margin:calc(var(--vao)*1.75) 0 var(--vao);padding-top:3mm;max-width:158mm;font-size:var(--pt-fecho);line-height:var(--ent-fecho);font-weight:700;color:var(--c-titulo);text-wrap:balance;break-inside:avoid;}
p.fecho::before{content:"";position:absolute;left:0;top:0;width:11mm;height:.8mm;background:var(--c-destaque);}
/* decisao e cartao: so um filete marinho no topo; fundo marinho em UMA peca por documento (fundo:true) */
.decisao,.cartao{padding:2.6mm 0 0;margin:0 0 var(--vao);border-top:var(--pt-filete-titulo) solid var(--c-titulo);break-inside:avoid;}
.decisao .t,.cartao .t{margin:0 0 2.2mm;font-size:var(--pt-cartao-titulo);line-height:var(--ent-cartao-titulo);font-weight:700;color:var(--c-titulo);text-transform:uppercase;letter-spacing:.05em;}
.cartao .corpo{margin:0;}
.decisao .fecho-d{margin:2.4mm 0 0;font-weight:700;color:var(--c-titulo);}
.decisao.fundo,.cartao.fundo{background:var(--c-titulo);color:var(--c-branco);border-top:0;padding:4mm 4.4mm;border-radius:.7mm;}
.decisao.fundo .t,.cartao.fundo .t,.decisao.fundo .fecho-d{color:var(--c-branco);}
.decisao.fundo ol.num li::before{color:var(--c-sobre-escuro-rotulo);}
.cartao.fundo .corpo,.decisao.fundo ol.num li{color:var(--c-sobre-escuro-texto);}
/* figura */
.fig{margin:0 0 var(--vao);break-inside:avoid;}
.fig figcaption{margin:1.6mm 0 0;}
ol.num,ol.passos{list-style:none;counter-reset:n;margin:0;padding:0;}
ol.num li,ol.passos li{counter-increment:n;position:relative;padding-left:6mm;margin:0 0 1.6mm;break-inside:avoid;}
ol.num li::before{content:counter(n,lower-alpha) ")";position:absolute;left:0;top:0;font-weight:700;color:var(--c-destaque);}
ol.passos li::before{content:"";position:absolute;left:.4mm;top:1.3mm;width:1.7mm;height:1.7mm;border-radius:50%;background:currentColor;color:var(--c-destaque);}
ol.passos li{margin-bottom:2.4mm;}
ol.passos .a{display:block;font-weight:700;color:var(--c-titulo);}
ol.passos .e{display:block;}
/* dois */
.dois{display:grid;grid-template-columns:1fr 1fr;gap:0 8mm;margin:0 0 var(--vao);}
.dois>div{break-inside:avoid;}
.dois h2{margin-top:0;}
.dois p{margin-bottom:0;}
/* kpis */
.kpis{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:3mm 9mm;align-items:start;padding:3.5mm 0;margin:0 0 var(--vao);border-top:.5pt solid var(--c-fio);border-bottom:.5pt solid var(--c-fio);break-inside:avoid;}
.kpi .v{font-size:var(--pt-numero-grande);line-height:1;font-weight:700;color:var(--c-titulo);white-space:nowrap;}
.kpi.p .v{color:var(--c-destaque);}
.kpi .l{margin-top:1.6mm;max-width:44mm;font-size:var(--pt-legenda);line-height:var(--ent-legenda);color:var(--c-texto-pequeno);}
/* secao */
section.sec{margin:0 0 var(--vao);}
section.sec>h2{margin-top:0;}
.n{color:var(--c-destaque);margin-right:2.2mm;}
/* tabelas */
.tabela{margin:0 0 var(--vao);break-inside:avoid;}
table.t{table-layout:auto;}
.t th{padding:0 2mm 1.2mm 0;font-size:var(--pt-legenda);line-height:var(--ent-legenda);font-weight:600;color:var(--c-texto-pequeno);text-transform:uppercase;letter-spacing:.03em;border-bottom:.75pt solid var(--c-texto-pequeno);}
.t td{padding:1.6mm 2mm 1.6mm 0;border-bottom:.5pt solid var(--c-fio);overflow-wrap:anywhere;}
.t th:last-child,.t td:last-child{padding-right:0;}
.t td:first-child{font-weight:600;color:var(--c-titulo);}
.t .num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums lining-nums;}
.t.leve td:first-child{width:30%;}
.t.pilha th:nth-child(1),.t.pilha td:nth-child(1){width:34%;}
.t.pilha th:nth-child(2),.t.pilha td:nth-child(2){width:38%;}
.t.pilha td:nth-child(2),.t.pilha td:nth-child(3){font-weight:400;color:inherit;}
.t tr.falta td{color:var(--c-destaque);font-weight:700;}
.t tr.falta td:first-child{color:var(--c-destaque);}
/* linha do tempo */
ol.tl{break-inside:avoid;list-style:none;margin:0 0 var(--vao) 1.2mm;padding:0 0 0 5mm;border-left:.75pt solid var(--c-titulo);}
ol.tl li{position:relative;display:flex;gap:4mm;margin:0 0 2.4mm;break-inside:avoid;}
ol.tl li:last-child{margin-bottom:0;}
ol.tl li::before{content:"";position:absolute;left:-6.25mm;top:.9mm;width:2.2mm;height:2.2mm;border-radius:50%;background:var(--c-titulo);}
ol.tl .w{flex:0 0 24mm;font-weight:700;color:var(--c-titulo);}
ol.tl li.q::before{background:var(--c-destaque);width:3mm;height:3mm;left:-6.65mm;top:.6mm;}
ol.tl li.q .w,ol.tl li.q .x{color:var(--c-destaque);font-weight:700;}
/* nota */
.nota{margin:0 0 var(--vao);padding:1.6mm 0 0;border-top:var(--pt-filete-fino) solid var(--c-fio);font-size:var(--pt-legenda);line-height:var(--ent-legenda);color:var(--c-texto-pequeno);break-inside:avoid;}
/* corpo abaixo de 9 pt: petroleo (#156082) ficaria mais claro que #4d4d4d, entao o texto pequeno vai para marinho */
@container style(--pt-corpo:8.5pt){.n,ol.num li::before,ol.passos li::before,.t tr.falta td,.t tr.falta td:first-child,ol.tl li.q .w,ol.tl li.q .x{color:var(--c-titulo);}}
@container style(--pt-corpo:8.75pt){.n,ol.num li::before,ol.passos li::before,.t tr.falta td,.t tr.falta td:first-child,ol.tl li.q .w,ol.tl li.q .x{color:var(--c-titulo);}}
/* fontes (rodape) */
.fontes{margin-top:var(--mm-rodape-acima);padding-top:2mm;border-top:.5pt solid var(--c-fio);font-size:var(--pt-rodape-fonte);line-height:var(--ent-rodape-fonte);color:var(--c-texto-pequeno);break-inside:avoid;}
.fontes h3{margin:0 0 1.2mm;font-size:var(--pt-rodape-fonte);font-weight:700;color:var(--c-titulo);}
.fontes ol{columns:2;column-gap:8mm;margin:0;padding-left:4mm;}
.fontes li{break-inside:avoid;margin:0 0 .8mm;}
.fontes .val{margin:1.6mm 0 0;}
"""


def t(s):
    """Texto escapado com ^n^ (sup) e **x** (negrito)."""
    s = _h.escape(str(s), quote=False)
    s = re.sub(r"\^([^^]{1,12})\^", r"<sup>\1</sup>", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


_NUM = re.compile(r"^\s*(R\$|US\$|[+\-]?\d)")


def _lista(itens, cls):
    return f'<ol class="{cls}">' + "".join(f"<li>{t(i)}</li>" for i in itens) + "</ol>"


def pergunta(texto):
    return f'<p class="perg">{t(texto)}</p>'


def fecho(texto):
    return f'<p class="fecho">{t(texto)}</p>'


def grafico(nome, dados, largura_mm=None, legenda=None, fmt="a4"):
    """Bloco de grafico da biblioteca graficos/: ValueError claro se o nome nao existe ou o dado nao serve."""
    from graficos import obter
    cap = f"<figcaption>{t(legenda)}</figcaption>" if legenda else ""
    return f'<figure class="fig">{obter(nome).html(dados, fmt, largura_mm)}{cap}</figure>'


def manchete(texto, pergunta=None):
    ant = f'<p class="ant">{t(pergunta)}</p>' if pergunta else ""
    return f"{ant}<h1>{t(texto)}</h1>"


def lead(texto):
    return f'<p class="lead">{t(texto)}</p>'


def texto(texto):
    return f'<p class="texto">{t(texto)}</p>'


def decisao(titulo, itens, fecho=None, fundo=False):
    f = f'<p class="fecho-d">{t(fecho)}</p>' if fecho else ""
    return f'<div class="decisao{" fundo" if fundo else ""}"><p class="t">{t(titulo)}</p>{_lista(itens, "num")}{f}</div>'


def cartao(titulo, texto, fundo=False):
    return f'<div class="cartao{" fundo" if fundo else ""}"><p class="t">{t(titulo)}</p><p class="corpo">{t(texto)}</p></div>'


def dois(esq, dir):
    col = lambda c: f'<div><h2>{t(c["titulo"])}</h2><p>{t(c["texto"])}</p></div>'
    return f'<div class="dois">{col(esq)}{col(dir)}</div>'


def kpis(itens):
    if len(itens) != 3:
        raise ValueError(f"kpis pede exatamente 3 numeros, recebeu {len(itens)}")
    return '<div class="kpis">' + "".join(
        f'<div class="kpi{" p" if i.get("principal") else ""}"><div class="v">{t(i["valor"])}</div>'
        f'<div class="l">{t(i["legenda"])}</div></div>' for i in itens) + "</div>"


def secao(numero, titulo, corpo_html):
    return f'<section class="sec"><h2><span class="n">{t(numero)}</span>{t(titulo)}</h2>{corpo_html}</section>'


def tabela_preco(colunas, linhas, num=None):
    if num is None:  # coluna e numerica se toda celula comeca por numero ou moeda
        num = [i for i in range(len(colunas)) if i > 0 and all(_NUM.match(str(l[i])) for l in linhas)]
    cls = lambda i: ' class="num"' if i in num else ""
    th = "".join(f"<th{cls(i)}>{t(c)}</th>" for i, c in enumerate(colunas))
    tr = "".join("<tr>" + "".join(f"<td{cls(i)}>{t(c)}</td>" for i, c in enumerate(l)) + "</tr>" for l in linhas)
    return f'<div class="tabela"><table class="t preco"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def tabela_leve(linhas):
    tr = "".join(f"<tr><td>{t(a)}</td><td>{t(b)}</td></tr>" for a, b in linhas)
    return f'<div class="tabela"><table class="t leve"><tbody>{tr}</tbody></table></div>'


def tabela_pilha(colunas, linhas):
    if len(colunas) != 3:
        raise ValueError("tabela_pilha pede 3 colunas")
    th = "".join(f"<th>{t(c)}</th>" for c in colunas)
    tr = "".join("<tr>" + "".join(f"<td>{t(c)}</td>" for c in l) + "</tr>" for l in linhas)
    return f'<div class="tabela"><table class="t pilha"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def passos(itens):
    li = "".join(f'<li><span class="a">{t(i["acao"])}</span><span class="e">{t(i["texto"])}</span></li>' for i in itens)
    return f'<ol class="passos b">{li}</ol>'


def linha_do_tempo(marcos):
    if not 3 <= len(marcos) <= 6:
        raise ValueError(f"linha_do_tempo pede 3 a 6 marcos, recebeu {len(marcos)}")
    li = "".join(f'<li{" class=q" if m.get("destaque") else ""}><span class="w">{t(m["quando"])}</span>'
                 f'<span class="x">{t(m["texto"])}</span></li>' for m in marcos)
    return f'<ol class="tl">{li}</ol>'


def estado(linhas, falta, rotulo_falta="A fazer"):
    tr = "".join(f"<tr><td>{t(a)}</td><td>{t(b)}</td></tr>" for a, b in linhas)
    tr += f'<tr class="falta"><td>{t(rotulo_falta)}</td><td>{t(falta)}</td></tr>'
    return f'<div class="tabela"><table class="t leve estado"><tbody>{tr}</tbody></table></div>'


def nota(texto):
    return f'<p class="nota">{t(texto)}</p>'


def fontes(itens, validade=None, titulo="Fontes"):
    v = f'<p class="val">{t(validade)}</p>' if validade else ""
    return f'<footer class="fontes"><h3>{t(titulo)}</h3>{_lista(itens, "f")}{v}</footer>'


# tipo do bloco -> (funcao, campos obrigatorios). 'secao' e tratado no montar (corpo e lista de blocos).
BLOCOS = {
    "pergunta": (pergunta, ("texto",)),
    "manchete": (manchete, ("texto",)),
    "fecho": (fecho, ("texto",)),
    "grafico": (grafico, ("nome", "dados")),
    "lead": (lead, ("texto",)),
    "texto": (texto, ("texto",)),
    "decisao": (decisao, ("titulo", "itens")),
    "cartao": (cartao, ("titulo", "texto")),
    "dois": (dois, ("esq", "dir")),
    "kpis": (kpis, ("itens",)),
    "secao": (None, ("numero", "titulo", "corpo")),
    "tabela_preco": (tabela_preco, ("colunas", "linhas")),
    "tabela_leve": (tabela_leve, ("linhas",)),
    "tabela_pilha": (tabela_pilha, ("colunas", "linhas")),
    "passos": (passos, ("itens",)),
    "linha_do_tempo": (linha_do_tempo, ("marcos",)),
    "estado": (estado, ("linhas", "falta")),
    "nota": (nota, ("texto",)),
    "fontes": (fontes, ("itens",)),
}


TABELAS = ("tabela_preco", "tabela_leve", "tabela_pilha", "estado")


def css_documento(lista, fmt):
    """CSS dos blocos + italico estatico da pergunta + css(fmt) so dos graficos usados na lista (recursivo)."""
    from graficos import css_base, obter
    uso = []

    def varre(l):
        for b in l:
            if b.get("tipo") == "grafico" and b.get("nome") not in uso:
                uso.append(b.get("nome"))
            varre(b.get("corpo", []))
    varre(lista)
    base = css_base(fmt)
    graf = "".join(obter(n).css(fmt).replace(base, "") for n in uso)
    uri = (Path(__file__).resolve().parent / "fontes" / "OpenSans-Italic.ttf").as_uri()
    face = f"@font-face{{font-family:'Open Sans';font-weight:400;font-style:italic;src:url('{uri}') format('truetype');}}"
    return face + "\n" + CSS + (base + graf if uso else "")


def renderizar_bloco(b, fmt="a4"):
    """Um bloco {tipo, ...} vira HTML. 'secao' renderiza o corpo recursivamente."""
    tipo = b.get("tipo")
    if tipo not in BLOCOS:
        raise ValueError(f"bloco desconhecido: {tipo!r}. Validos: {', '.join(sorted(BLOCOS))}")
    fn, obrig = BLOCOS[tipo]
    falta = [c for c in obrig if c not in b]
    if falta:
        raise ValueError(f"bloco '{tipo}' sem o campo {', '.join(falta)}")
    args = {k: v for k, v in b.items() if k != "tipo"}
    if tipo == "secao":
        return secao(b["numero"], b["titulo"], "".join(renderizar_bloco(x, fmt) for x in b["corpo"]))
    if tipo == "grafico":
        args["fmt"] = fmt
    return fn(**args)
