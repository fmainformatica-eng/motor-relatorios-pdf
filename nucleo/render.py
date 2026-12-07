"""HTML -> PDF pelo Edge headless, carimba cabecalho e folio e mede a ocupacao de cada pagina."""
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import pymupdf

try:
    from . import pos, tokens
except ImportError:
    import pos, tokens

EDGES = (
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
)
MM = 72 / 25.4


def _edge():
    for e in EDGES:
        if os.path.exists(e):
            return e
    raise FileNotFoundError("msedge.exe nao encontrado")


def _esperar(pdf, limite=90):
    """O msedge volta antes de terminar: espera o arquivo existir e parar de crescer."""
    ant = -1
    for _ in range(limite):
        if pdf.exists() and pdf.stat().st_size > 0:
            tam = pdf.stat().st_size
            if tam == ant:
                return
            ant = tam
        time.sleep(1)
    raise TimeoutError(f"o Edge nao gerou {pdf} em {limite} s")


def _ocupacao(raw, formato):
    """Fracao da area util (entre margem de topo e de pe) que vai do topo ate o fim do ultimo conteudo."""
    t = tokens.carregar(formato)
    top = t["margens"]["topo_mm"]["alvo"] * MM
    pe = t["margens"].get("pe_mm", t["margens"].get("rodape_mm"))["alvo"] * MM
    doc = pymupdf.open(str(raw))
    res = []
    for p in doc:
        area = p.rect.height - top - pe
        ys = [b[3] for b in p.get_text("blocks") if b[4].strip()]
        ys += [d["rect"].y1 for d in p.get_drawings() if d["rect"].height > 0 or d["rect"].width > 0]
        ys += [i["bbox"][3] for i in p.get_image_info()]
        fim = min(max(ys), p.rect.height - pe) if ys else top
        res.append(round(max(fim - top, 0) / area, 3))
    doc.close()
    return res


def renderizar(html, pdf, formato, contexto="", titulo_doc="", png_dir=None, carimbar=True, png_dpi=70):
    """carimbar=False (folha deitada, cabecalho e folio no proprio HTML) copia o PDF do Edge sem o pos.py; png_dpi so afeta os PNG."""
    html, pdf = Path(html).resolve(), Path(pdf).resolve()
    pdf.parent.mkdir(parents=True, exist_ok=True)
    raw = pdf.with_suffix(".raw.pdf")
    perfil = tempfile.mkdtemp(prefix="edge-pdf-")
    try:
        raw.unlink(missing_ok=True)
        pdf.unlink(missing_ok=True)
        try:
            r = subprocess.run([_edge(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                                f"--user-data-dir={perfil}", "--virtual-time-budget=8000",
                                f"--print-to-pdf={raw}", html.as_uri()],
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=120)
        except subprocess.TimeoutExpired as e:
            raise RuntimeError(f"o Edge passou de 120 s e foi encerrado ao renderizar {html.name}") from e
        if r.returncode != 0:  # processo morto com erro: falha rapido, sem esperar 90 s por um PDF que nao vem
            try:
                _esperar(raw, limite=5)
            except TimeoutError:
                err = (r.stderr or b"").decode("utf-8", "replace").strip()[-300:]
                raise RuntimeError(f"o Edge saiu com codigo {r.returncode} sem gerar {raw.name} ({html.name}): {err or 'sem mensagem'}") from None
        _esperar(raw)
        if carimbar:
            ocup = _ocupacao(raw, formato)
            pos.carimbar(raw, pdf, formato, contexto, titulo_doc)
        else:
            ocup = []
            shutil.copyfile(raw, pdf)
    finally:
        raw.unlink(missing_ok=True)
        shutil.rmtree(perfil, ignore_errors=True)
    pngs = []
    doc = pymupdf.open(str(pdf))
    if png_dir:
        Path(png_dir).mkdir(parents=True, exist_ok=True)
        for p in doc:
            f = Path(png_dir) / f"{pdf.stem}-p{p.number + 1:02d}.png"
            p.get_pixmap(dpi=png_dpi).save(str(f))
            pngs.append(str(f))
    n = len(doc)
    doc.close()
    return {"pdf": str(pdf), "paginas": n, "ocupacao": ocup, "pngs": pngs}
