"""Folha tecnica (1 pagina, A4 ou A5) sobre o nucleo unico: tokens -> CSS, render.py -> PDF, verificar.py -> prova.

Uso: python folha.py <config.json> <conteudo.md|.json> <pasta_saida> --formato a4|a5 [--sem-verificar]

Config (folha.json): slug, subtipo, contexto, titulo_doc, ajuste{a4|a5:{corpo:[min,max], manchete:pt}}.
Conteudo (.json; o hub aceita tambem CONTEUDO.md `chave | texto | fonte`): {secao, topo, folha, manchete, <chaves do tipo>,
  catalogo{titulo, legenda[[tipo,texto]], areas[{nome, itens[[nome, o_que_faz, tipo]]}]}, fontes}.
Subtipos de diagrama (PADRAO.md T1 a T7): um modulo por tipo em folha_tipos/ (contrato no topo de folha_tipos/__init__.py);
subtipo desconhecido ou ainda nao portado falha listando os disponiveis.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import render, tokens, verificar  # noqa: E402
import critica as crit  # noqa: E402
import folha_tipos  # noqa: E402
from folha_tipos.comum import e, faixa, legenda, marc  # noqa: E402

TRAVESSAO = re.compile("[—–]")

# Nenhum hex fixo: --f-borda (contorno de cartao e filete de area) e --f-linha (conector, seta e tracejado) apontam para
# tokens do DS (fio #d9d9d9 e texto_pequeno #4d4d4d). Os azuis-acinzentados antigos (#b3c2d0, #8a9eb1) foram trocados em
# 06/12 por diferenca visual pequena (0,4% a 2,8% dos pixels, so as proprias linhas; conferido nos 14 PDFs folha-*).
CSS = """
:root{--f-borda:var(--c-fio);--f-linha:var(--c-texto-pequeno);--G:3mm;--CW:33%;}
.folha{display:flex;flex-direction:column;justify-content:space-between;height:calc(var(--area-h) - 0.6mm);}
.folha h1{margin:var(--mm-cabecalho-para-manchete) 0 0;font-size:var(--pt-manchete);}
.tt{display:flex;justify-content:space-between;align-items:baseline;gap:4mm;border-bottom:var(--pt-filete-titulo) solid var(--c-titulo);padding-bottom:1.6mm;}
.tt h2{margin:0;font-size:var(--pt-fecho);line-height:1.2;}
.tt .leg{display:flex;flex-wrap:wrap;gap:1mm 4.5mm;font-size:var(--pt-legenda);line-height:1.2;color:var(--c-texto-pequeno);}
.tt .leg .lead{font-weight:600;color:var(--c-texto);}
.lg{display:inline-flex;align-items:center;gap:1.3mm;white-space:nowrap;}
.mk{width:2.8mm;height:2.8mm;flex:none;}
.fer{margin-top:var(--mm-vao-entre-blocos);}
.cols{display:grid;grid-template-columns:repeat(2,1fr);column-gap:6mm;margin-top:3mm;}
.ar{margin-bottom:2mm;}
.ar h3{margin:0 0 1.4mm;font-size:var(--pt-cartao-titulo);line-height:1.2;font-weight:700;color:var(--c-destaque);padding-bottom:1mm;border-bottom:0.5pt solid var(--f-borda);}
.ar ul{list-style:none;margin:0;padding:0;}
.ar li{display:flex;gap:1.6mm;align-items:flex-start;margin:0 0 1.6mm;}
.ar li .mk{margin-top:0.5mm;}
.ar li b{display:block;font-size:var(--pt-corpo);line-height:1.2;font-weight:700;color:var(--c-texto);}
.ar li span{display:block;font-size:var(--pt-legenda);line-height:1.25;color:var(--c-texto-pequeno);}
.rod{border-top:var(--pt-filete-fino) solid var(--c-fio);padding-top:2mm;margin-top:var(--mm-vao-entre-blocos);display:flex;justify-content:space-between;gap:8mm;
 font-size:var(--pt-rodape-fonte);line-height:1.38;color:var(--c-texto-pequeno);}
.rod b{color:var(--c-texto);font-weight:600;} .rod .n{white-space:nowrap;font-weight:700;color:var(--c-titulo);}
@media screen and (max-width:700px){
 body{padding:5mm;}
 .folha{height:auto;}
 .cols{grid-template-columns:1fr;}
 .tt{flex-wrap:wrap;} .rod{flex-wrap:wrap;gap:2mm;}
}
"""



def carrega_conteudo(arq, modulo):
    arq = Path(arq)
    if arq.suffix.lower() == ".json":
        return json.loads(arq.read_text(encoding="utf-8"))
    if not hasattr(modulo, "le_md"):
        raise ValueError(f"o tipo '{modulo.NOME}' le so conteudo .json (recebeu {arq.name})")
    return modulo.le_md(arq)


def validar(doc):
    erros = []
    for k in ("manchete", "fontes", "catalogo"):
        if not doc.get(k):
            erros.append(f"falta '{k}'")
    for s in _textos(doc):
        if TRAVESSAO.search(s):
            erros.append(f"travessao no texto: {s[:50]!r}")
    if erros:
        raise ValueError("conteudo invalido:\n- " + "\n- ".join(erros))


def _textos(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _textos(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from _textos(v)


# ---------------------------------------------------------------- componentes (devolvem HTML; texto escapado aqui)

def area(a):
    li = "".join(f'<li>{marc(t)}<div><b>{e(n)}</b><span>{e(d)}</span></div></li>' for n, d, t in a["itens"])
    return f'<section class="ar"><h3>{e(a["nome"])}</h3><ul>{li}</ul></section>'


def grade(areas, colunas=2):
    """Distribui as areas em `colunas` colunas, na ordem; devolve o HTML da grade."""
    cols = [[] for _ in range(colunas)]
    for i, a in enumerate(areas):
        cols[i * colunas // max(len(areas), 1)].append(a)
    return "".join('<div class="col">' + "".join(area(a) for a in col) + "</div>" for col in cols)


def catalogo(cat):
    lead = f'<span class="lead">{e(cat.get("legenda_titulo", "Marcador:"))}</span>'
    leg = f'<div class="leg">{lead}{legenda(cat.get("legenda", []))}</div>'
    return f'<div class="fer">{faixa(cat["titulo"], leg)}<div class="cols">{grade(cat["areas"])}</div></div>'


# ---------------------------------------------------------------- pagina

def _area_mm(formato):
    t = tokens.carregar(formato)
    m, h = t["margens"], t["pagina"]["altura_mm"]
    pe = m["pe_mm"]["alvo"] if "pe_mm" in m else m["rodape_mm"]["alvo"]
    return h - m["topo_mm"]["alvo"] - pe, t


def montar_html(cfg, doc, formato, corpo_pt):
    area_h, t = _area_mm(formato)
    aj = dict((cfg.get("ajuste", {}).get(formato) or {}))
    ajuste = {"corpo": corpo_pt}
    if "manchete" in aj:
        ajuste["manchete"] = aj["manchete"]
    validar(doc)
    tipo = folha_tipos.obter(cfg.get("subtipo", "hub"))
    miolo = tipo.html(doc, cfg, formato)
    extra = f":root{{--area-h:{area_h}mm;}}"
    fontes = doc["fontes"][len("Fontes: "):] if doc["fontes"].startswith("Fontes: ") else doc["fontes"]
    rod = f'<div class="rod"><div><b>Fontes:</b> {e(fontes)}</div><div class="n">Folha {e(doc.get("folha", ""))}</div></div>'
    h1 = f'<h1>{e(doc["manchete"])}</h1>'
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{e(doc["manchete"])}</title><style>\n{tokens.css(formato, ajuste)}\n{extra}\n{CSS}{tipo.css(formato)}</style></head>'
            f'<body><main class="folha f-{formato}">{h1}{miolo}{catalogo(doc["catalogo"])}{rod}</main></body></html>')


def montar(config, conteudo, saida, formato="a4", verificar_pdf=True):
    formato = formato.lower()
    cfg = json.loads(Path(config).read_text(encoding="utf-8"))
    doc = carrega_conteudo(conteudo, folha_tipos.obter(cfg.get("subtipo", "hub")))
    contexto = cfg.get("contexto") or doc.get("secao", "")
    titulo_doc = cfg.get("titulo_doc") or doc.get("topo", "")
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    nome = f"{cfg.get('slug', 'folha')}-{formato}"
    lo, hi = cfg["ajuste"][formato]["corpo"]
    passo, corpo, melhor = 0.25, hi, None
    while corpo >= lo - 1e-9:  # do maior corpo para o menor: o primeiro que cabe em 1 folha sem sobrepor
        h = saida / f"{nome}.html"
        h.write_text(montar_html(cfg, doc, formato, corpo), encoding="utf-8")
        r = render.renderizar(h, saida / f"{nome}.pdf", formato, contexto, titulo_doc, png_dir=saida / "png")
        rel = verificar.Relatorio()
        with pymupdf.open(r["pdf"]) as d:
            verificar.checa_sobreposicao(rel, d)
        r["corpo"] = corpo
        print(f"  corpo {corpo} pt: {r['paginas']} folha(s), ocupacao {r['ocupacao']}, sobreposicao {'FALHA' if rel.falhou else 'ok'}")
        if r["paginas"] == 1 and not rel.falhou:
            melhor = r
            break
        corpo = round(corpo - passo, 2)
    if melhor is None:
        raise RuntimeError(f"nenhum corpo entre {lo} e {hi} pt coube em 1 folha sem sobreposicao: reduza o conteudo")
    res = {**melhor, "html": str(saida / f"{nome}.html")}
    if verificar_pdf:
        p = subprocess.run([sys.executable, "-X", "utf8", str(AQUI / "verificar.py"), res["pdf"], "--formato", formato,
                            "--tipo", "folha", "--max-folhas", "1", "--html", res["html"]],
                           capture_output=True, text=True, encoding="utf-8")
        print(p.stdout.rstrip())
        res["verificador"] = (p.stdout.strip().splitlines() or [""])[-1]
        if p.stderr.strip():
            print(p.stderr.strip()[-500:])
        res["critica"] = crit.critica(res["html"])
        print(chr(10).join(crit.relatorio(res["critica"])))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("config")
    ap.add_argument("conteudo")
    ap.add_argument("saida")
    ap.add_argument("--formato", choices=("a4", "a5"), default="a4")
    ap.add_argument("--sem-verificar", action="store_true")
    ap.add_argument("--critica-estrita", action="store_true", help="achado real do impeccable detect derruba (saida 3)")
    a = ap.parse_args()
    try:
        r = montar(a.config, a.conteudo, a.saida, a.formato, not a.sem_verificar)
    except (ValueError, NotImplementedError, RuntimeError) as ex:
        print(f"ERRO: {ex}", file=sys.stderr)
        return 2
    print(f"{r['pdf']}: corpo {r['corpo']} pt")
    if a.critica_estrita and r.get("critica", {}).get("reais"):
        return 3
    return 0 if r.get("verificador", "RESULTADO PASSA").endswith("PASSA") else 1


if __name__ == "__main__":
    sys.exit(main())
