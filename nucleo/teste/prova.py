"""Teste real do nucleo: renderiza ola.html em A4 e A5 e prova fontes, piso, espiral, cabecalho e folio."""
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import render, tokens  # noqa: E402

CONTEXTO, TITULO = "Prova do nucleo", "Ola nucleo, dezembro de 2026"
AJUSTE = {"a4": None, "a5": {"corpo": 8.5}}


def gerar(fmt):
    html = (AQUI / "ola.html").read_text(encoding="utf-8").replace("/*TOKENS*/", tokens.css(fmt, AJUSTE[fmt]))
    dest = AQUI / f"ola-{fmt}.html"
    dest.write_text(html, encoding="utf-8")
    return render.renderizar(dest, AQUI / f"ola-{fmt}.pdf", fmt, CONTEXTO, TITULO, png_dir=AQUI / "png")


def provar(fmt, r):
    doc = pymupdf.open(r["pdf"])
    falhas, menor, x1 = [], 99, {}
    for p in doc:
        nr = p.number + 1
        for f in p.get_fonts(full=True):
            tipo, nome = f[2], f[3]
            if tipo == "Type3" or "OpenSans" not in nome.replace(" ", "") or f[1] == "n/a":  # f[1] = extensao do arquivo embutido
                falhas.append(f"p{nr} fonte {tipo} {nome}")
        sp = [(s, b) for b in p.get_text("dict")["blocks"] if b["type"] == 0 for l in b["lines"] for s in l["spans"] if s["text"].strip()]
        menor = min([menor] + [s["size"] for s, _ in sp])
        corpo = [s for s, _ in sp if s["size"] < 9 and s["size"] >= 7.5 and "ELEVA" not in s["text"]]
        txt = p.get_text()
        if "ELEVA" not in txt or TITULO.upper() not in txt or CONTEXTO.upper() not in txt:
            falhas.append(f"p{nr} sem cabecalho")
        fol = [s for s, _ in sp if s["text"].strip() == str(nr) and "Bold" in s["font"] and s["origin"][1] > p.rect.height * 0.9]
        if not fol:
            falhas.append(f"p{nr} sem folio")
            continue
        # x do primeiro texto de corpo (primeiro span depois do cabecalho, abaixo do topo)
        corpo_sp = [s for s, _ in sp if s["bbox"][1] > 20 * 72 / 25.4 * 0.5 and s["origin"][1] > 14 * 72 / 25.4]
        x1[nr] = round(min(s["bbox"][0] for s in corpo_sp) / (72 / 25.4), 2)
        print(f"  p{nr}: x do corpo {x1[nr]} mm | folio x {fol[0]['bbox'][0] / (72 / 25.4):.1f} mm {fol[0]['font']} {fol[0]['size']:.1f} pt")
    if menor < 7.45:
        falhas.append(f"menor letra {menor:.2f} pt")
    if fmt == "a5" and len(x1) >= 2 and not (x1[1] > x1[2] and abs(x1[1] - 17) < 0.5 and abs(x1[2] - 10) < 0.5):
        falhas.append(f"espiral: {x1}")
    print(f"{fmt}: {r['paginas']} pag, menor letra {menor:.2f} pt, ocupacao {r['ocupacao']}, fontes:",
          sorted({(f[2], f[3]) for p in doc for f in p.get_fonts(full=True)}))
    return falhas


if __name__ == "__main__":
    tudo = []
    for fmt in ("a4", "a5"):
        tudo += [f"{fmt}: {x}" for x in provar(fmt, gerar(fmt))]
    print("FALHAS:", tudo if tudo else "nenhuma")
    sys.exit(1 if tudo else 0)
