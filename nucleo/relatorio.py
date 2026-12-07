#!/usr/bin/env python
"""Relatorio de oportunidade em A4 deitado: template + conteudo + numeros -> HTML unico -> PDF (Edge) -> PNG -> verificador.

Uso: python nucleo/relatorio.py <template.json> <conteudo.json> <numeros.json> <pasta_saida>
Saida em <pasta_saida>: <slug>.pdf, <slug>.html e png/<slug>-pNN.png (um por folha).
Codigo de saida: 0 = PDF gerado e sem FALHA no verificador; 1 = conteudo invalido, numero sem marca ou fonte, ou FALHA.

Template (templates/relatorio/*.json): tipo, slug, titulo_doc, pagina, tipografia, limites (titulo_max, apoio_max, nota_max,
fonte_max, folhas_min, folhas_max) e folhas[{id, peca, zoom?, itens{min,max}, exige[]}]. Ele manda na ordem das folhas, na peca
de cada uma e nos limites. Pecas: resumo, corrida_log, mapa_prazos, cartao_oferta, matriz_portas, passos.
Conteudo: {empresa, folhas[{id, titulo, apoio, dados, fonte, nota?, soma?}]}; manda nos textos, nos dados de cada peca e nos
ids de numeros ({{n:id}}). Todo numero impresso vem do numeros.json, com a marca (est.) quando e estimativa.
Cada folha: titulo que diz o achado, uma frase de apoio, UMA peca, rodape com a fonte (e a base arquivo:linha dos numeros) e o numero da folha.
Atalhos do conteudo: na corrida_log, {"rotulo","n":"id"} puxa valor e texto do numeros.json; "soma" ({total, parcelas[], texto})
vira a linha com data-soma que o verificador refaz; numero grande so entra por {{n:id}}.
"""
import html as _html
import json
import re
import shutil
import sys
from pathlib import Path

NUCLEO = Path(__file__).resolve().parent
if str(NUCLEO) not in sys.path:
    sys.path.insert(0, str(NUCLEO))
import numeros  # noqa: E402
import render  # noqa: E402
import tokens  # noqa: E402
import verificar  # noqa: E402
from graficos import _relatorio as R  # noqa: E402
from graficos import cartao_oferta, corrida_log, mapa_prazos, matriz_portas  # noqa: E402

FMT = "a4"
TRAVESSOS = ("—", "–")
GRAFICOS = {"corrida_log": corrida_log, "mapa_prazos": mapa_prazos, "matriz_portas": matriz_portas}
LISTA = {"resumo": "colunas", "corrida_log": "itens", "mapa_prazos": "linhas", "cartao_oferta": "cartoes",
         "matriz_portas": "itens", "passos": "passos"}
GAP_CARTOES_MM = 8.0
RE_TAGS = re.compile(r"<[^>]+>")
RE_SPAN_INTEIRO = re.compile(r'^<span data-n="([A-Za-z0-9_.\-]+)">([^<]*)</span>$')
RE_DATA = re.compile(r"\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2}|\d{2}/\d{4}|\b(?:19|20)\d{2}\b")

CSS_FOLHA = """
@page{size:%(w)smm %(h)smm;margin:0;}
html,body{margin:0;padding:0;background:var(--c-branco);}
body{font-size:%(corpo)spt;}
.folha{position:relative;width:%(w)smm;height:%(hf)smm;padding:%(top)smm %(lados)smm %(pe)smm;display:flex;flex-direction:column;
overflow:hidden;break-after:page;page-break-after:always;}
.folha:last-child{break-after:auto;page-break-after:auto;}
.cab{display:flex;justify-content:space-between;align-items:baseline;margin:0 0 6mm;padding-bottom:1.8mm;
border-bottom:.5pt solid var(--c-fio);font-size:%(miudo)spt;font-weight:600;color:var(--c-texto-pequeno);}
.cab span{letter-spacing:.05em;text-transform:uppercase;}
.cab b{font-weight:700;color:var(--c-titulo);}
.folha h1{margin:0 0 3.5mm;font-size:%(titulo)spt;line-height:1.18;font-weight:700;color:var(--c-titulo);text-wrap:balance;}
.apoio{margin:0 0 7mm;font-size:%(apoio)spt;line-height:1.35;color:var(--c-texto);}
.corpo{flex:1;min-height:0;}
.peca{margin:0;}
.extra{margin:6mm 0 0;}
.extra p{margin:0 0 2.2mm;}
.soma{font-size:11pt;font-weight:600;line-height:1.35;color:var(--c-titulo);}
.nota{font-size:%(nota)spt;line-height:1.4;color:var(--c-texto);}
.rod{display:flex;justify-content:space-between;align-items:flex-end;gap:10mm;margin:0;padding-top:2mm;
border-top:.5pt solid var(--c-fio);font-size:%(corpo)spt;line-height:1.3;color:var(--c-texto-pequeno);}
.rod p{margin:0;}
.rod-f{max-width:205mm;}
.rod-n{white-space:nowrap;text-align:right;}
.rod-n b{color:var(--c-titulo);font-weight:700;padding-left:4mm;}
.rs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:14mm;}
.rs-c{min-width:0;}
.rs-p{margin:2mm 0 4mm;font-size:10.5pt;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--c-destaque);}
.rs-n{border-top:1.1pt solid var(--c-titulo);padding-top:5mm;font-size:40pt;line-height:1.05;font-weight:700;
color:var(--c-titulo);white-space:nowrap;}
.rs-l{margin:2mm 0 6mm;font-size:12.5pt;font-weight:600;line-height:1.3;color:var(--c-texto);}
.rs-t{margin:0;font-size:12pt;line-height:1.5;color:var(--c-texto);}
.rs-r{margin:20mm 0 0;padding-top:7mm;border-top:.5pt solid var(--c-fio);font-size:14pt;line-height:1.45;color:var(--c-texto);}
.rs-r b{color:var(--c-titulo);font-weight:700;}
.ps{display:grid;grid-template-columns:40mm minmax(0,1fr) 58mm;column-gap:8mm;}
.ps>*{margin:0;padding:6.4mm 0;border-bottom:.5pt solid var(--c-fio);}
.ps>.h{padding:0 0 1.6mm;border-bottom:1.1pt solid var(--c-titulo);font-size:9pt;font-weight:700;letter-spacing:.05em;
text-transform:uppercase;color:var(--c-destaque);}
.ps-q{font-size:15pt;font-weight:700;line-height:1.2;color:var(--c-titulo);}
.ps-a{font-size:11.5pt;line-height:1.4;color:var(--c-texto);}
.ps-a b{display:block;font-size:14pt;font-weight:700;line-height:1.25;color:var(--c-titulo);margin-bottom:.8mm;}
.ps-w{font-size:11.5pt;line-height:1.4;color:var(--c-texto);}
.cartoes{display:grid;column-gap:%(gap)smm;align-items:stretch;}
.cartoes>.gr{width:auto!important;display:flex;}
.cartoes>.gr>.cartao{flex:1;height:auto;}
"""


# Linhas mais altas que as das pecas (que foram pensadas para meia folha); o zoom do template faz o resto.
CSS_CORRIDA = (".folha .gr-corrida_log .cl>*{min-height:8.2mm;}.folha .gr-corrida_log .cl>*:nth-last-child(-n+3){min-height:4.6mm;}"
               ".folha .gr-corrida_log .cl-t i{top:1.5mm;bottom:1.5mm;}")
CSS_MAPA = ".folha .gr-mapa_prazos .mp>*{min-height:9.4mm;}"
CSS_MATRIZ = ".folha .gr-matriz_portas td{padding-top:2.6mm;padding-bottom:2.6mm;}"
CSS_MAPA_HOJE = ".folha .gr-mapa_prazos .mp>*:nth-child(-n+2),.folha .gr-mapa_prazos .mp>*:nth-last-child(-n+2){min-height:4.8mm;}"


class RelatorioErro(Exception):
    """Template ou conteudo fora do contrato. .erros guarda uma linha por problema."""

    def __init__(self, erros):
        self.erros = [erros] if isinstance(erros, str) else list(erros)
        super().__init__("; ".join(self.erros))


# ---------------------------------------------------------------- utilidades

def _ler_json(caminho, o_que):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise RelatorioErro("%s nao abre como JSON (%s): %s" % (o_que, Path(caminho).name, e)) from None


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def _visivel(s):
    """Texto que o leitor ve: sem tags e com as entidades desfeitas."""
    return _html.unescape(RE_TAGS.sub("", s))


def _ids_da_folha(obj, acc=None):
    """Ids citados por {{n:id}}, por 'n' (atalho da corrida) e por soma (total e parcelas)."""
    acc = set() if acc is None else acc
    if isinstance(obj, str):
        acc |= numeros.ids_usados(obj)
    elif isinstance(obj, list):
        for x in obj:
            _ids_da_folha(x, acc)
    elif isinstance(obj, dict):
        if isinstance(obj.get("n"), str):
            acc.add(obj["n"])
        if isinstance(obj.get("total"), str) and isinstance(obj.get("parcelas"), list):
            acc.add(obj["total"])
            acc.update(p for p in obj["parcelas"] if isinstance(p, str))
        for v in obj.values():
            _ids_da_folha(v, acc)
    return acc


def _preencher_n(obj, cad):
    """Atalho da corrida_log: {"rotulo", "n": id} vira valor (do numeros.json) e texto {{n:id}}."""
    if isinstance(obj, list):
        for x in obj:
            _preencher_n(x, cad)
    elif isinstance(obj, dict):
        if isinstance(obj.get("n"), str) and "rotulo" in obj and obj["n"] in cad and isinstance(cad[obj["n"]].valor, (int, float)):
            obj["valor"] = cad[obj["n"]].valor
            obj["texto"] = "{{n:%s}}" % obj.pop("n")
        for v in obj.values():
            _preencher_n(v, cad)


def _sem_quebra(obj):
    """Espaco que nao quebra linha entre 'R$' e o valor e antes de '(est.)', em todo texto (o span do numero inclusive)."""
    if isinstance(obj, str):
        return obj.replace("R$ ", "R$\u00a0").replace(" (est.)", "\u00a0(est.)")
    if isinstance(obj, list):
        return [_sem_quebra(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _sem_quebra(v) for k, v in obj.items()}
    return obj


def _elevar(d, chave):
    """Campo que a peca escapa (R.valor): se for um <span data-n> inteiro, passa o texto puro e o id para a peca remontar o span."""
    v = d.get(chave) if isinstance(d, dict) else None
    m = RE_SPAN_INTEIRO.match(v) if isinstance(v, str) else None
    if m:
        d[chave] = _html.unescape(m.group(2))
        d["id"] = m.group(1)


def _linhas_base(ids, cad):
    """'medicoes.csv, linhas 2 a 6, 11' a partir das fontes arquivo:linha dos numeros usados na folha."""
    por_arq = {}
    for i in ids:
        arq, _, lin = cad[i].fonte.rpartition(":")
        por_arq.setdefault(Path(arq).name, set()).add(int(lin))
    partes = []
    for arq in sorted(por_arq):
        ls, grupos = sorted(por_arq[arq]), []
        for n in ls:
            if grupos and n == grupos[-1][-1] + 1:
                grupos[-1].append(n)
            else:
                grupos.append([n])
        txt = ", ".join(("%d\u00a0a\u00a0%d" % (g[0], g[-1])) if len(g) >= 3 else ", ".join(map(str, g)) for g in grupos)
        partes.append("%s, linha%s %s" % (arq, "s" if len(ls) > 1 else "", txt))
    return "Base: " + "; ".join(partes) + "." if partes else ""


# ---------------------------------------------------------------- validacao

def validar(tpl, cont, cad):
    erros = []
    lim, tfolhas, cfolhas = tpl.get("limites", {}), tpl.get("folhas"), cont.get("folhas")
    if not isinstance(tfolhas, list) or not tfolhas:
        raise RelatorioErro("template sem a lista 'folhas'")
    if not isinstance(cfolhas, list):
        raise RelatorioErro("conteudo sem a lista 'folhas'")
    ids_t, ids_c = [f["id"] for f in tfolhas], [f.get("id") for f in cfolhas if isinstance(f, dict)]
    if ids_t != ids_c:
        erros.append("as folhas do conteudo (%s) devem seguir a ordem do template (%s)" % (", ".join(map(str, ids_c)), ", ".join(ids_t)))
    if not lim.get("folhas_min", 1) <= len(tfolhas) <= lim.get("folhas_max", 99):
        erros.append("o template tem %d folha(s); o limite e de %s a %s" % (len(tfolhas), lim.get("folhas_min"), lim.get("folhas_max")))
    for s in _strings(tpl):
        if any(t in s for t in TRAVESSOS):
            erros.append("travessao no template: %r" % s[:40])
    for s in _strings(cont):
        if any(t in s for t in TRAVESSOS):
            erros.append("travessao no conteudo: %r" % s[:40])
    if not isinstance(cont.get("empresa"), str) or not cont["empresa"].strip():
        erros.append("conteudo sem 'empresa'")
    for ft, fc in zip(tfolhas, cfolhas):
        onde = "folha '%s'" % ft["id"]
        if ft["peca"] not in LISTA:
            erros.append("%s: peca '%s' desconhecida (%s)" % (onde, ft["peca"], ", ".join(LISTA)))
            continue
        if not isinstance(fc, dict):
            erros.append("%s: deve ser um objeto" % onde)
            continue
        for campo, chave in (("titulo", "titulo_max"), ("apoio", "apoio_max"), ("nota", "nota_max"), ("fonte", "fonte_max")):
            v = fc.get(campo)
            if campo in ("titulo", "apoio", "fonte") and (not isinstance(v, str) or not v.strip()):
                erros.append("%s: falta '%s'" % (onde, campo))
            elif isinstance(v, str):
                n = len(_visivel(numeros.resolver(v, cad))) if not numeros.ids_usados(v) - set(cad) else len(_visivel(v))
                if chave in lim and n > lim[chave]:
                    erros.append("%s: '%s' tem %d caracteres; o limite do template e %d" % (onde, campo, n, lim[chave]))
        for ex in ft.get("exige", []):
            if not (fc.get(ex) or (isinstance(fc.get("dados"), dict) and fc["dados"].get(ex))):
                erros.append("%s: o template exige '%s'" % (onde, ex))
        lista = (fc.get("dados") or {}).get(LISTA[ft["peca"]])
        if not isinstance(lista, list):
            erros.append("%s: dados.%s deve ser uma lista" % (onde, LISTA[ft["peca"]]))
        else:
            it = ft.get("itens", {})
            if not it.get("min", 0) <= len(lista) <= it.get("max", 99):
                erros.append("%s: %d item(ns) em dados.%s; o template pede de %s a %s" % (onde, len(lista), LISTA[ft["peca"]], it.get("min"), it.get("max")))
        zoom = ft.get("zoom", 1)
        if not isinstance(zoom, (int, float)) or not 1 <= zoom <= 1.8:
            erros.append("%s: zoom %r fora de 1 a 1,8" % (onde, zoom))
        sm = fc.get("soma")
        if sm is not None and (not isinstance(sm, dict) or not isinstance(sm.get("parcelas"), list) or not sm.get("total") or not sm.get("texto")):
            erros.append("%s: 'soma' precisa de total, parcelas[] e texto" % onde)
    if erros:
        raise RelatorioErro(erros)


def avisos_numero_digitado(cont):
    """Digitos soltos nos textos (fora de {{n:id}}, de datas e das marcas de eixo): o numero deveria vir do numeros.json."""
    achados = []
    for f in cont["folhas"]:
        for campo in ("titulo", "apoio", "nota"):
            achados += [(f["id"], campo, s) for s in [f.get(campo)] if isinstance(s, str)]
        for sub in ("colunas", "itens", "cartoes", "passos"):
            for s in _strings((f.get("dados") or {}).get(sub)):
                achados.append((f["id"], sub, s))
    saida = []
    for fid, campo, s in achados:
        limpo = RE_DATA.sub("", numeros.RE_MARCADOR.sub("", s))
        m = re.search(r"\d+", limpo)
        if m and not (campo == "itens" and re.fullmatch(r"[\d-]+", s)):
            saida.append("%s/%s: digito solto '%s'" % (fid, campo, limpo[max(0, m.start() - 12):m.end() + 12].strip()))
    return saida


# ---------------------------------------------------------------- pecas

def _soma_p(sm, classe="soma"):
    parcelas = ",".join(sm["parcelas"])
    return '<p class="%s" data-soma="%s:%s">%s</p>' % (classe, _html.escape(sm["total"]), _html.escape(parcelas), R.texto(sm["texto"]))


def _peca_resumo(d, _w):
    cols = []
    for c in d["colunas"]:
        corpo = _soma_p(c["soma"], "rs-t") if c.get("soma") else '<p class="rs-t">%s</p>' % R.texto(c.get("texto", ""))
        cols.append('<div class="rs-c"><p class="rs-p">%s</p><div class="rs-n">%s</div><p class="rs-l">%s</p>%s</div>'
                    % (R.texto(c["pergunta"]), R.texto(c["numero"]), R.texto(c["legenda"]), corpo))
    rec = '<p class="rs-r"><b>Recomendação:</b> %s</p>' % R.texto(d["recomendacao"]) if d.get("recomendacao") else ""
    return '<div class="rs">%s</div>%s' % ("".join(cols), rec), ""


def _peca_passos(d, _w):
    linhas = ['<p class="h">Quando</p><p class="h">O que fazer</p><p class="h">Quem</p>']
    for p in d["passos"]:
        linhas.append('<p class="ps-q">%s</p><p class="ps-a"><b>%s</b>%s</p><p class="ps-w">%s</p>'
                      % (R.texto(p["quando"]), R.texto(p["acao"]), R.texto(p.get("detalhe", "")), R.texto(p["quem"])))
    return '<div class="ps">%s</div>' % "".join(linhas), ""


def _peca_corrida(d, w):
    d = dict(d, nota=False)
    for r in d["itens"] + [d["heroi"]]:
        _elevar(r, "texto")
    return corrida_log.html(d, FMT, w), corrida_log.css(FMT) + CSS_CORRIDA


def _peca_mapa(d, w):
    for l in d["linhas"]:
        for m in l.get("marcos") or []:
            _elevar(m, "texto")
        if l.get("faixa"):
            _elevar(l["faixa"], "texto")
    return mapa_prazos.html(d, FMT, w), mapa_prazos.css(FMT) + CSS_MAPA + (CSS_MAPA_HOJE if d.get("hoje") else "")


def _peca_cartoes(d, w):
    n = len(d["cartoes"])
    larg = (w - GAP_CARTOES_MM * (n - 1)) / n
    saida = []
    for c in d["cartoes"]:
        for x in c.get("numeros") or []:
            _elevar(x, "valor")
        saida.append(cartao_oferta.html(c, FMT, larg))
    return '<div class="cartoes" style="grid-template-columns:repeat(%d,minmax(0,1fr))">%s</div>' % (n, "".join(saida)), cartao_oferta.css(FMT)


def _peca_matriz(d, w):
    for t in d.get("totais") or []:
        _elevar(t, "valor")
    return matriz_portas.html(d, FMT, w), matriz_portas.css(FMT) + CSS_MATRIZ


PECAS = {"resumo": _peca_resumo, "passos": _peca_passos, "corrida_log": _peca_corrida, "mapa_prazos": _peca_mapa,
         "cartao_oferta": _peca_cartoes, "matriz_portas": _peca_matriz}


# ---------------------------------------------------------------- montagem

def montar(tpl, cont, cad):
    """Devolve (html, ids_por_folha). Levanta RelatorioErro ou numeros.NumerosErro."""
    validar(tpl, cont, cad)
    cont = json.loads(json.dumps(cont))   # copia: o preenchimento nao mexe no que o chamador leu
    for f in cont["folhas"]:
        _preencher_n(f.get("dados"), cad)
    ids = [sorted(_ids_da_folha(f)) for f in cont["folhas"]]
    res = _sem_quebra(numeros.resolver_estrutura(cont, cad))
    pg, tp, lim = tpl["pagina"], tpl["tipografia"], tpl["limites"]
    util_mm = pg["largura_mm"] - 2 * pg["margem_mm"]["lados"]
    total, css_pecas, folhas = len(res["folhas"]), {}, []
    for n, (ft, f) in enumerate(zip(tpl["folhas"], res["folhas"]), 1):
        zoom = float(ft.get("zoom", 1))
        try:
            corpo, css = PECAS[ft["peca"]](f["dados"], round(util_mm / zoom, 3))
        except (ValueError, KeyError, TypeError) as e:
            raise RelatorioErro("folha '%s' (%s): %s" % (ft["id"], ft["peca"], e if isinstance(e, ValueError) else "dado faltando %s" % e)) from None
        css_pecas[ft["peca"]] = css
        extra = (_soma_p(f["soma"]) if f.get("soma") else "") + ('<p class="nota">%s</p>' % R.texto(f["nota"]) if f.get("nota") else "")
        base = _linhas_base(ids[n - 1], cad)
        rodape_f = " ".join(x for x in (R.texto(f["fonte"]), _html.escape(base)) if x)
        peca = '<div class="peca" style="zoom:%s;width:%smm">%s</div>' % (zoom, round(util_mm / zoom, 3), corpo) if zoom != 1 else '<div class="peca">%s</div>' % corpo
        folhas.append(
            '<section class="folha" id="%s" data-folha="%d">'
            '<header class="cab"><span>%s</span><b>%s</b></header>'
            '<h1>%s</h1><p class="apoio">%s</p>'
            '<div class="corpo">%s%s</div>'
            '<footer class="rod"><p class="rod-f">%s</p><p class="rod-n">(est.) = estimativa<b>%d de %d</b></p></footer></section>'
            % (_html.escape(ft["id"]), n, R.texto(tpl["titulo_doc"]), R.texto(res["empresa"]), R.texto(f["titulo"]), R.texto(f["apoio"]),
               peca, ('<div class="extra">%s</div>' % extra) if extra else "", rodape_f, n, total))
    css_pg = CSS_FOLHA % {"w": pg["largura_mm"], "h": pg["altura_mm"], "hf": pg["altura_mm"] - 0.4, "top": pg["margem_mm"]["topo"],
                          "lados": pg["margem_mm"]["lados"], "pe": pg["margem_mm"]["pe"], "gap": GAP_CARTOES_MM, "corpo": tp["corpo_min_pt"],
                          "miudo": tp["miudo_min_pt"], "titulo": tp["titulo_pt"], "apoio": tp["apoio_pt"], "nota": tp["nota_pt"]}
    doc = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>%s</title><style>\n%s\n%s\n%s</style></head><body>%s</body></html>'
           % (_html.escape(tpl["titulo_doc"]), tokens.css(FMT), "".join(css_pecas.values()), css_pg, "".join(folhas)))
    return doc, ids


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) != 4:
        print("uso: python nucleo/relatorio.py <template.json> <conteudo.json> <numeros.json> <pasta_saida>")
        return 2
    caminho_t, caminho_c, caminho_n, saida = argv[0], argv[1], argv[2], Path(argv[3])
    try:
        tpl, cont = _ler_json(caminho_t, "template"), _ler_json(caminho_c, "conteudo")
        cad = numeros.carregar(caminho_n, base_dir=Path(caminho_c).resolve().parent)
        for a in avisos_numero_digitado(cont):
            print("AVISO %s" % a)
        html_txt, _ = montar(tpl, cont, cad)
    except numeros.NumerosErro as e:
        print("ERRO nos numeros (%s):" % Path(caminho_n).name)
        for linha in e.erros:
            print("  - %s" % linha)
        return 1
    except RelatorioErro as e:
        print("ERRO no relatorio:")
        for linha in e.erros:
            print("  - %s" % linha)
        return 1
    slug = tpl["slug"]
    saida.mkdir(parents=True, exist_ok=True)
    png_dir = saida / "png"
    if png_dir.exists():
        for f in png_dir.glob("%s-p*.png" % slug):
            f.unlink()
    arq_html, arq_pdf = saida / ("%s.html" % slug), saida / ("%s.pdf" % slug)
    arq_html.write_text(html_txt, encoding="utf-8")
    r = render.renderizar(arq_html, arq_pdf, FMT, png_dir=png_dir, carimbar=False, png_dpi=110)
    print("pdf: %s\nhtml: %s\npng: %d arquivo(s) em %s\nfolhas: %d (esperadas %d)" % (r["pdf"], arq_html, len(r["pngs"]), png_dir, r["paginas"], len(tpl["folhas"])))
    if r["paginas"] != len(tpl["folhas"]):
        print("FALHA paginas: o PDF tem %d pagina(s) e o template pede %d (conteudo vazando para outra folha)" % (r["paginas"], len(tpl["folhas"])))
        return 1
    rel = verificar.checagens_relatorio(r["pdf"], arq_html, {"numeros": caminho_n})
    print("\n".join(rel.linhas))
    print("RESULTADO FALHA" if rel.falhou else "RESULTADO PASSA")
    return 1 if rel.falhou else 0


if __name__ == "__main__":
    sys.exit(main())
