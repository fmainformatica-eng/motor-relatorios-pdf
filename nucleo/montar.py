"""Monta um documento: template JSON + conteudo JSON -> HTML -> PDF ajustado -> verificador.

Uso: python montar.py <template.json> <conteudo.json> <pasta_saida> --formato a4|a5
Conteudo: lista de blocos [{tipo, ...}] ou {"contexto":..., "titulo_doc":..., "blocos":[...]}.
Template: tipo, slug, permitidos, obrigatorios, composicao{min_graficos, max_tabelas_seguidas}, max_folhas{a4,a5}, ultima_min, meio_min,
          ajuste{a4|a5:{corpo:[min,max], vao:[min,max]}}  (vao em mm entre blocos; preso as faixas dos tokens,
          erro claro se o template pedir fora delas).
"""
import argparse
import itertools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import blocos, render, tokens  # noqa: E402
import critica as crit  # noqa: E402

TRAVESSAO = re.compile("[—–]")


def _todos(lista):
    for b in lista:
        yield b
        if b.get("tipo") == "secao":
            yield from _todos(b.get("corpo", []))


def _textos(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _textos(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from _textos(v)


def validar(tpl, lista):
    """Levanta ValueError com a lista de problemas do conteudo contra o template."""
    erros = []
    tipos = [b.get("tipo") for b in _todos(lista)]
    for b in _todos(lista):
        if b.get("tipo") not in tpl["permitidos"]:
            erros.append(f"bloco '{b.get('tipo')}' nao e permitido no tipo {tpl['tipo']} (permitidos: {', '.join(tpl['permitidos'])})")
        if b.get("tipo") == "secao" and any(x.get("tipo") == "secao" for x in b.get("corpo", [])):
            erros.append("secao nao pode conter secao")
    for o in tpl["obrigatorios"]:
        if o not in tipos:
            erros.append(f"falta o bloco obrigatorio '{o}' do tipo {tpl['tipo']}")
    for o in ("manchete", "fontes"):
        if tipos.count(o) > 1:
            erros.append(f"bloco '{o}' so pode aparecer uma vez")
    if lista and lista[0].get("tipo") != "manchete" and not (
            lista[0].get("tipo") == "pergunta" and len(lista) > 1 and lista[1].get("tipo") == "manchete"):
        erros.append("o primeiro bloco deve ser a manchete (ou a pergunta, logo antes da manchete)")
    for i, b in enumerate(lista):
        if b.get("tipo") == "pergunta" and (i + 1 >= len(lista) or lista[i + 1].get("tipo") != "manchete"):
            erros.append("a pergunta vem sempre logo acima da manchete")
    if tipos.count("pergunta") > 1 or tipos.count("fecho") > 1:
        erros.append("'pergunta' e 'fecho' so podem aparecer uma vez")
    if "fecho" in tipos:
        resto = [b.get("tipo") for b in lista if b.get("tipo") != "fontes"]
        if resto[-1] != "fecho":
            erros.append("o 'fecho' fecha o documento: vem por ultimo, so antes das fontes")
    if sum(1 for b in _todos(lista) if b.get("fundo")) > 1:
        erros.append("fundo marinho em uma peca so por documento (v11: uma peca por folha); ha mais de uma com fundo:true")
    erros += composicao(tpl, lista)
    if lista and lista[-1].get("tipo") != "fontes" and "fontes" in tipos:
        erros.append("o bloco 'fontes' deve ser o ultimo")
    for s in _textos(lista):
        if TRAVESSAO.search(s):
            erros.append(f"travessao no texto: {s[:50]!r}")
    if erros:
        raise ValueError("conteudo invalido:\n- " + "\n- ".join(erros))


def composicao(tpl, lista):
    """Regras de composicao do template: minimo de graficos e maximo de tabelas seguidas (por bloco-pai)."""
    comp = tpl.get("composicao") or {}
    erros = []
    graficos = sum(1 for b in _todos(lista) if b.get("tipo") == "grafico")
    if graficos < comp.get("min_graficos", 0):
        erros.append(f"documento sem grafico suficiente: {graficos} de no minimo {comp['min_graficos']} (bloco 'grafico'; v11: um desenho por folha de dado)")
    maximo = comp.get("max_tabelas_seguidas")

    def varre(blocos_, onde):
        seg = 0
        for b in blocos_:
            seg = seg + 1 if b.get("tipo") in blocos.TABELAS else 0
            if maximo is not None and seg > maximo:
                erros.append(f"{seg} tabelas em sequencia {onde} (maximo {maximo}); intercale um grafico ou um paragrafo")
                seg = 0
            if b.get("tipo") == "secao":
                varre(b.get("corpo", []), f"na secao '{b.get('titulo', '')}'")
    varre(lista, "no documento")
    return erros


def _passos(a, b, passo):
    v, out = a, []
    while v <= b + 1e-9:
        out.append(round(v, 2))
        v += passo
    return out


def faixas(formato):
    """Faixas [min, max] do token: vao entre blocos (mm) e corpo (pt). Fonte unica dos limites do ajustador."""
    t = tokens.carregar(formato)
    v, c = t["espacos"]["vao_entre_blocos"], t["escala"]["corpo"]
    return (v["min"], v["max"]), (c["min"], c["max"])


def conferir_ajuste(tpl, formato):
    """Erro claro se o template pede vao ou corpo fora da faixa do token."""
    (vmin, vmax), (cmin, cmax) = faixas(formato)
    aj = tpl["ajuste"][formato]
    erros = []
    a, b = aj["vao"]
    if a < vmin or b > vmax or a > b:
        erros.append(f"ajuste.{formato}.vao {aj['vao']} mm fora da faixa do token espacos.vao_entre_blocos [{vmin}, {vmax}] mm")
    a, b = aj["corpo"]
    if a < cmin or b > cmax or a > b:
        erros.append(f"ajuste.{formato}.corpo {aj['corpo']} pt fora da faixa do token escala.corpo [{cmin}, {cmax}] pt")
    if erros:
        raise ValueError(f"template {tpl.get('slug', '?')}: " + "; ".join(erros))


def _html(fmt, titulo, corpo_html, corpo_pt, vao, css_blocos):
    return ("<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\">"
            f"<title>{blocos.t(titulo)}</title><style>\n{tokens.css(fmt, {'corpo': corpo_pt})}\n{css_blocos}\n"
            f":root{{--vao:{vao}mm;}}</style></head><body>{corpo_html}</body></html>")


def _falha(r, max_folhas, ultima_min, meio_min):
    """Quanto o resultado foge do alvo: 0 = cabe, folhas do meio com o minimo e a ultima com o minimo."""
    meio = sum(max(meio_min - o, 0) for o in r["ocupacao"][:-1])
    return max(r["paginas"] - max_folhas, 0) * 10 + meio + max(ultima_min - r["ocupacao"][-1], 0)


def montar(template, conteudo, saida, formato="a4", verificar=True):
    formato = formato.lower()
    tpl = json.loads(Path(template).read_text(encoding="utf-8"))
    cont = json.loads(Path(conteudo).read_text(encoding="utf-8"))
    lista = cont if isinstance(cont, list) else cont["blocos"]
    contexto = "" if isinstance(cont, list) else cont.get("contexto", "")
    titulo_doc = next((b.get("texto", "") for b in lista if b.get("tipo") == "manchete"), "")
    if not isinstance(cont, list):
        titulo_doc = cont.get("titulo_doc", titulo_doc)
    validar(tpl, lista)
    formato_ok = formato if formato in ("a4", "a5") else "a4"
    corpo_html = "".join(blocos.renderizar_bloco(b, formato_ok) for b in lista)
    css_blocos = blocos.css_documento(lista, formato_ok)

    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    nome = f"{tpl['slug']}-{formato}"
    tmp = saida / "_ajuste"
    tmp.mkdir(exist_ok=True)
    conferir_ajuste(tpl, formato)
    aj = tpl["ajuste"][formato]
    (vmin, vmax), (cmin, cmax) = faixas(formato)
    max_folhas, ultima_min = tpl["max_folhas"][formato], tpl.get("ultima_min", 0.5)
    meio_min = tpl.get("meio_min", 0.7)
    corpos = _passos(max(aj["corpo"][0], cmin), min(aj["corpo"][1], cmax), 0.25)[::-1]
    vaos = _passos(max(aj["vao"][0], vmin), min(aj["vao"][1], vmax), 0.5)[::-1]  # preso a faixa do token
    melhor = None
    for c, v in itertools.product(corpos, vaos):
        html = tmp / f"{nome}-c{c}-v{v}.html"
        html.write_text(_html(formato, titulo_doc, corpo_html, c, v, css_blocos), encoding="utf-8")
        r = render.renderizar(html, tmp / f"{nome}-c{c}-v{v}.pdf", formato, contexto, titulo_doc)
        r.update(corpo=c, vao=v, html=html, falha=_falha(r, max_folhas, ultima_min, meio_min))
        print(f"  tentativa corpo {c} pt, vao {v} mm: {r['paginas']} folhas, ocupacao {r['ocupacao']}, falha {r['falha']:.2f}")
        if melhor is None or r["falha"] < melhor["falha"]:
            melhor = r
        if r["falha"] == 0:
            break

    pdf, html_final = saida / f"{nome}.pdf", saida / f"{nome}.html"
    shutil.copyfile(melhor["pdf"], pdf)
    shutil.copyfile(melhor["html"], html_final)
    shutil.rmtree(tmp, ignore_errors=True)
    png_dir = saida / "png"
    png_dir.mkdir(exist_ok=True)
    pngs = []
    with pymupdf.open(str(pdf)) as d:
        for p in d:
            f = png_dir / f"{nome}-p{p.number + 1:02d}.png"
            p.get_pixmap(dpi=70).save(str(f))
            pngs.append(str(f))
    res = {"pdf": str(pdf), "html": str(html_final), "paginas": melhor["paginas"], "ocupacao": melhor["ocupacao"],
           "corpo": melhor["corpo"], "vao": melhor["vao"], "pngs": pngs, "cabe": melhor["falha"] == 0}
    print(f"{nome}: {res['paginas']} folhas (max {max_folhas}), ocupacao {res['ocupacao']}, corpo {res['corpo']} pt, vao {res['vao']} mm")
    if verificar:
        v = AQUI / "verificar.py"
        if v.exists():
            p = subprocess.run([sys.executable, "-X", "utf8", str(v), str(pdf), "--formato", formato, "--tipo", "documento",
                                "--max-folhas", str(max_folhas), "--html", str(html_final)],
                               capture_output=True, text=True, encoding="utf-8")
            print(p.stdout.rstrip())
            res["verificador"] = (p.stdout.strip().splitlines() or [""])[-1]
            if p.stderr.strip():
                print(p.stderr.strip()[-500:])
        else:
            res["verificador"] = "verificar.py ausente"
        res["critica"] = crit.critica(html_final)
        print(chr(10).join(crit.relatorio(res["critica"])))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("template")
    ap.add_argument("conteudo")
    ap.add_argument("saida")
    ap.add_argument("--formato", choices=("a4", "a5"), default="a4")
    ap.add_argument("--sem-verificar", action="store_true")
    ap.add_argument("--critica-estrita", action="store_true", help="achado real do impeccable detect derruba (saida 3)")
    a = ap.parse_args()
    try:
        r = montar(a.template, a.conteudo, a.saida, a.formato, not a.sem_verificar)
    except (ValueError, RuntimeError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    if a.critica_estrita and r.get("critica", {}).get("reais"):
        return 3
    return 0 if r.get("verificador", "RESULTADO PASSA").endswith("PASSA") else 1


if __name__ == "__main__":
    sys.exit(main())
