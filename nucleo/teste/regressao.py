"""Regressao do verificador: PDFs defeituosos gerados na hora (pasta temporaria, apagada no fim) DEVEM falhar,
e as amostras boas de ../../amostras DEVEM passar. Saida 0 = tudo como esperado.

Uso: python regressao.py [pasta-de-amostras]   (padrao ../../amostras; python SEM -I: precisa do pymupdf do site do usuario)
Toda amostra com .html irmao e checada tambem no celular (verificar.py --html): reprovar la reprova a regressao.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
NUCLEO = AQUI.parent
AMOSTRAS = NUCLEO.parent / "amostras"
sys.path.insert(0, str(NUCLEO))
import pos, tokens  # noqa: E402

MM = 72 / 25.4
PAPEL = {"a4": (210, 297), "a5": (148, 210)}
PESO = {"regular": "OpenSans-Regular.ttf", "semibold": "OpenSans-SemiBold.ttf", "bold": "OpenSans-Bold.ttf"}
PRETO, CINZA, VERMELHO, TITULO = "#000000", "#4d4d4d", "#ff0000", "#153d63"
LONGO = "Texto corrido com mais de quarenta caracteres para valer como paragrafo de corpo."


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def pdf_com(caminho, formato, paginas, carimbar=True):
    """paginas: lista de paginas; cada pagina e lista de (x_mm, y_mm, texto, pt, cor, peso). y_mm e a linha de base."""
    w, h = PAPEL[formato]
    doc = pymupdf.open()
    for itens in paginas:
        pg = doc.new_page(width=w * MM, height=h * MM)
        for nome, arq in PESO.items():
            pg.insert_font(fontname="OS" + nome, fontfile=str(tokens.FONTES / arq))
        for x, y, txt, pt, cor, peso in itens:
            pg.insert_text((x * MM, y * MM), txt, fontname="OS" + peso, fontsize=pt, color=rgb(cor))
    bruto = Path(str(caminho) + ".bruto.pdf") if carimbar else caminho
    doc.save(str(bruto))
    doc.close()
    if carimbar:
        pos.carimbar(bruto, caminho, formato, "Regressao", "Documento de teste")
        bruto.unlink()
    return caminho


def corpo_bom(x=20, topo=40):
    """Duas caixas de texto distintas, dentro da margem de 20 mm do A4 (no A5 passa x=17)."""
    return [(x, topo, "Titulo do teste de regressao", 18, TITULO, "bold"),
            (x, topo + 14, LONGO, 10, PRETO, "regular"),
            (x, topo + 60, "Segundo bloco do corpo, com texto suficiente para a pagina.", 10, PRETO, "regular")]


def type3(caminho):
    """PDF minimo escrito a mao com uma fonte Type3."""
    cs = b"BT /F1 12 Tf 100 700 Td (aaa) Tj ET"
    charproc = b"600 0 d0 0 0 500 500 re f"
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [0.001 0 0 0.001 0 0] "
            b"/CharProcs << /a 6 0 R >> /Encoding << /Type /Encoding /Differences [97 /a] >> /FirstChar 97 /LastChar 97 /Widths [600] >>",
            b"<< /Length %d >>\nstream\n%s\nendstream" % (len(cs), cs),
            b"<< /Length %d >>\nstream\n%s\nendstream" % (len(charproc), charproc)]
    out, off = bytearray(b"%PDF-1.4\n"), []
    for n, o in enumerate(objs, 1):
        off.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (n, o)
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    for o in off:
        out += b"%010d 00000 n \n" % o
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    caminho.write_bytes(bytes(out))
    return caminho


def verificar(pdf, formato, tipo="documento", html=None):
    cmd = [sys.executable, "-X", "utf8", str(NUCLEO / "verificar.py"), str(pdf), "--formato", formato, "--tipo", tipo]
    if html:
        cmd += ["--html", str(html)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout.splitlines()


HTML_LARGURA_FIXA = ("<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\">"
                     "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>t</title></head>"
                     "<body><div style=\"width:190mm;height:20mm;background:#d9d9d9\">largura fixa em mm</div></body></html>")


def tipo_da(pdf):
    """Tipo de ocupacao do verificador para uma amostra.

    Galeria conta como folha de proposito: e uma fila de secoes independentes (cada uma com break-inside:avoid), e a
    ultima folha acaba onde a ultima secao acaba; branco no pe ali nao e quebra de texto corrido. No tipo folha o
    verificador mantem a checagem e so rebaixa o branco no pe a AVISO (impresso a cada rodada). Todas as outras
    checagens (letra, cor, margem, sobreposicao, folio, celular) valem inteiras para galeria e folha.
    """
    return "folha" if pdf.stem.startswith(("folha", "galeria")) else "documento"


def casos(d):
    """(nome, formato, pdf, checagem que deve FALHAR, html opcional para a checagem de celular)."""
    c = []
    c.append(("pagina de uma frase carimbada", "a4",
              pdf_com(d / "frase.pdf", "a4", [[(20, 40, "Uma frase so.", 10, PRETO, "regular")]]), "quebra"))
    c.append(("sem cabecalho nem folio", "a4",
              pdf_com(d / "sem-cab.pdf", "a4", [corpo_bom()], carimbar=False), "cabecalho"))
    c.append(("sem cabecalho nem folio (folio)", "a4", d / "sem-cab.pdf", "folio"))
    c.append(("titulo 16 mm dentro da espiral A5", "a5",
              pdf_com(d / "espiral.pdf", "a5", [[(1, 40, "Titulo do teste de regressao", 18, TITULO, "bold")] + corpo_bom(17)[1:]]), "margem"))
    c.append(("corpo de 8 pt preto", "a4",
              pdf_com(d / "corpo8.pdf", "a4", [[corpo_bom()[0], (20, 54, LONGO, 8, PRETO, "regular"), corpo_bom()[2]]]), "corpo_minimo"))
    c.append(("texto vermelho", "a4",
              pdf_com(d / "vermelho.pdf", "a4", [[corpo_bom()[0], (20, 54, LONGO, 10, VERMELHO, "regular"), corpo_bom()[2]]]), "cor_paleta"))
    c.append(("fonte Type3", "a4", type3(d / "type3.pdf"), "fontes"))
    c.append(("travessao", "a4",
              pdf_com(d / "travessao.pdf", "a4", [[corpo_bom()[0], (20, 54, "Texto com travessao " + chr(0x2014) + " proibido pela ordem do Owner, em frase longa.", 10, PRETO, "regular"), corpo_bom()[2]]]), "travessao"))
    c.append(("texto de 7,5 pt em #595959", "a4",
              pdf_com(d / "cinza-claro.pdf", "a4", [[corpo_bom()[0], (20, 54, LONGO, 7.5, "#595959", "regular"), corpo_bom()[2]]]), "cor_texto_pequeno"))
    c.append(("branco no pe acima do limite", "a4",
              pdf_com(d / "vazio.pdf", "a4", [[corpo_bom()[0], corpo_bom()[1]]]), "ocupacao"))
    c.append(("dois textos um sobre o outro", "a4",
              pdf_com(d / "sobreposto.pdf", "a4", [corpo_bom() + [(20, 54, "Texto que cai em cima do paragrafo de corpo.", 10, PRETO, "regular")]]), "sobreposicao"))
    html = d / "largura-fixa.html"
    html.write_text(HTML_LARGURA_FIXA, encoding="utf-8")
    c.append(("html com largura fixa em mm (celular)", "a4", pdf_com(d / "celular.pdf", "a4", [corpo_bom()]), "celular", html))
    return [x if len(x) == 5 else x + (None,) for x in c]


def main(argv=None):
    amostras = Path(argv[0]) if argv else AMOSTRAS
    falhas, total = 0, 0
    print("Defeituosos (o verificador deve FALHAR na checagem indicada):")
    with tempfile.TemporaryDirectory(prefix="regressao-pdf-") as tmp:
        for nome, fmt, pdf, check, html in casos(Path(tmp)):
            total += 1
            rc, linhas = verificar(pdf, fmt, html=html)
            achou = [l for l in linhas if l.startswith("FALHA " + check + ":")]
            ok = rc == 1 and bool(achou)
            falhas += not ok
            print("  %s  %-36s -> %s" % ("PEGOU" if ok else "NAO PEGOU", nome, achou[0][:110] if achou else "rc=%d, sem FALHA %s" % (rc, check)))
    print("Amostras boas (devem PASSAR):")
    for pdf in sorted(amostras.glob("*.pdf")):
        total += 1
        fmt = pdf.stem.rsplit("-", 1)[1]
        html = pdf.with_suffix(".html")  # o celular so se checa no HTML irmao do PDF; amostra com html e checada sempre
        rc, linhas = verificar(pdf, fmt, tipo_da(pdf), html if html.exists() else None)
        ok = rc == 0 and linhas[-1:] == ["RESULTADO PASSA"]
        falhas += not ok
        print("  %s  %s" % ("PASSOU" if ok else "FALHOU", pdf.name + (" (+celular)" if html.exists() else "")) + ("" if ok else "  " + "; ".join(l for l in linhas if l.startswith("FALHA"))[:200]))
    print("REGRESSAO %s (%d casos, %d com problema)" % ("PASSA" if not falhas else "FALHA", total, falhas))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
