"""Gera uma pagina A4 deitada com as quatro pecas do relatorio de oportunidade (dados ficticios) e renderiza PDF e PNG.

Pecas: corrida_log, mapa_prazos, cartao_oferta e matriz_portas (nucleo/graficos). Saida em nucleo/teste/saida/ (ignorada pelo git):
pecas-relatorio.html, .pdf, png/pecas-relatorio-p01.png (70 dpi, do render) e pecas-relatorio-grande.png (140 dpi, para conferir a olho).
Codigo de saida 0 = uma pagina, sem texto fora da area util. Uso: python nucleo/teste/gerar_pecas_relatorio.py (sem -I: precisa do pymupdf).
"""
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
NUCLEO = AQUI.parent
SAIDA = AQUI / "saida"
sys.path.insert(0, str(NUCLEO))
import graficos  # noqa: E402
import render  # noqa: E402
import tokens  # noqa: E402
from graficos import cartao_oferta, corrida_log, mapa_prazos, matriz_portas  # noqa: E402

PAGINA_MM = (297, 210)
MARGEM_MM = {"topo": 13, "dir": 20, "pe": 11, "esq": 20}   # margens dos tokens do A4, caixa de 257 mm na folha deitada
COLUNA_MM = 123.0
CSS_PAGINA = (
    "@page{size:%dmm %dmm;margin:%dmm %dmm %dmm %dmm;}"
    ".pg{display:grid;grid-template-columns:%smm %smm;column-gap:11mm;row-gap:6mm;}"
    ".q{min-width:0;}"
    ".q h2{margin:0 0 2.2mm;padding-bottom:1mm;border-bottom:.5pt solid var(--c-titulo);font-size:8.5pt;font-weight:700;"
    "letter-spacing:.05em;text-transform:uppercase;color:var(--c-titulo);}"
) % (*PAGINA_MM, MARGEM_MM["topo"], MARGEM_MM["dir"], MARGEM_MM["pe"], MARGEM_MM["esq"], COLUNA_MM, COLUNA_MM)

PECAS = (
    ("Corrida em escala logarítmica", corrida_log),
    ("Mapa de prazos", mapa_prazos),
    ("Cartão de oferta", cartao_oferta),
    ("Matriz de portas", matriz_portas),
)


def pagina():
    css = "".join(m.css("a4") for _, m in PECAS)
    corpo = "".join(f'<section class="q"><h2>{t}</h2>{m.html(m.EXEMPLO, "a4", COLUNA_MM)}</section>' for t, m in PECAS)
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Peças do relatório de oportunidade</title>'
            f'<style>\n{tokens.css("a4")}\n{CSS_PAGINA}\n{css}</style></head><body><div class="pg">{corpo}</div></body></html>')


def conferir(pdf):
    """Falhas: mais de uma pagina, ou palavra fora da area util (texto cortado ou vazando da folha)."""
    falhas = []
    doc = pymupdf.open(str(pdf))
    if len(doc) != 1:
        falhas.append(f"o PDF tem {len(doc)} paginas; deveria ter 1")
    mm = 72 / 25.4
    for p in doc:
        x0, x1 = MARGEM_MM["esq"] * mm - 1, (PAGINA_MM[0] - MARGEM_MM["dir"]) * mm + 1
        y1 = (PAGINA_MM[1] - MARGEM_MM["pe"]) * mm + 1
        for x_a, y_a, x_b, y_b, w, *_ in p.get_text("words"):
            if y_a < 13 * mm - 6 or y_a > y1 - 1 * mm:   # cabecalho e folio carimbados pelo render (geometria retrato)
                continue
            if x_a < x0 or x_b > x1 or y_b > y1:
                falhas.append(f"texto fora da area util: {w!r} em ({x_a / mm:.1f}, {y_a / mm:.1f}) mm")
    doc.close()
    return falhas


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    graficos.disponiveis()  # confere o contrato dos modulos (inclui as quatro pecas)
    html_ = SAIDA / "pecas-relatorio.html"
    html_.write_text(pagina(), encoding="utf-8")
    r = render.renderizar(html_, SAIDA / "pecas-relatorio.pdf", "a4", contexto="Peças do relatório",
                          titulo_doc="Exemplo fictício", png_dir=SAIDA / "png")
    doc = pymupdf.open(r["pdf"])
    doc[0].get_pixmap(dpi=140).save(str(SAIDA / "pecas-relatorio-grande.png"))
    doc.close()
    falhas = conferir(r["pdf"])
    print(f"pdf: {r['pdf']}\npng: {', '.join(r['pngs'])}\npaginas: {r['paginas']}  ocupacao: {r['ocupacao']}")
    for f in falhas:
        print("FALHA:", f)
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
