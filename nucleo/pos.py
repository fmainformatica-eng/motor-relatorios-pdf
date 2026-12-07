"""Pos-processamento: cabecalho e folio em cada pagina, com Open Sans estatica TrueType embutida."""
import pymupdf

try:
    from . import tokens
except ImportError:  # uso direto da pasta
    import tokens

MM = 72 / 25.4
_PERF = (("regular", "OpenSans-Regular.ttf"), ("semibold", "OpenSans-SemiBold.ttf"), ("bold", "OpenSans-Bold.ttf"))


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _geom(t, nr):
    """Retorna (x_esq, x_dir, topo, pe) do conteudo em mm para a pagina nr (1 = primeira)."""
    m = t["margens"]
    w = t["pagina"]["largura_mm"]
    if t["formato"] == "a4":
        return m["esquerda_mm"]["alvo"], w - m["direita_mm"]["alvo"], m["topo_mm"]["alvo"], m["rodape_mm"]["alvo"]
    e, x = m["lado_espiral_mm"]["alvo"], m["externa_mm"]["alvo"]
    top, pe = m["topo_mm"]["alvo"], m["pe_mm"]["alvo"]
    return (e, w - x, top, pe) if nr % 2 == 1 else (x, w - e, top, pe)


def carimbar(pdf_in, pdf_out, formato, contexto, titulo_doc):
    t = tokens.carregar(formato)
    cor = {k: _rgb(v["hex"]) for k, v in t["cores"].items() if isinstance(v, dict) and "hex" in v}
    esc = t["escala"]
    doc = pymupdf.open(str(pdf_in))
    fontes = {n: pymupdf.Font(fontfile=str(tokens.FONTES / a)) for n, a in _PERF}
    for page in doc:
        nr = page.number + 1
        xl, xr, topo, pe = _geom(t, nr)
        for n, a in _PERF:  # o MuPDF reconhece a fonte ja no documento e nao a duplica
            page.insert_font(fontname="OpenSans" + n.capitalize(), fontfile=str(tokens.FONTES / a))
        H = page.rect.height
        pt_cab = esc["cabecalho"]["alvo"]
        base = (topo - 4.2) * MM
        fio_y = (topo - 2.4) * MM

        def texto(x, y, s, n, pt, c):
            page.insert_text((x, y), s, fontname="OpenSans" + n.capitalize(), fontsize=pt, color=c)

        # cabecalho: ELEVA | contexto (esquerda), titulo_doc (direita)
        x = xl * MM
        texto(x, base, "ELEVA", "bold", pt_cab, cor["titulo"])
        x += fontes["bold"].text_length("ELEVA", pt_cab) + 4
        if contexto:
            page.draw_line((x, base - pt_cab * 0.75), (x, base + 1), color=cor["texto_pequeno"], width=0.5)
            texto(x + 4, base, contexto.upper(), "semibold", pt_cab, cor["texto_pequeno"])
        if titulo_doc:
            s = titulo_doc.upper()
            texto(xr * MM - fontes["semibold"].text_length(s, pt_cab), base, s, "semibold", pt_cab, cor["texto_pequeno"])
        page.draw_line((xl * MM, fio_y), (xr * MM, fio_y), color=cor["fio"], width=t["espacos"]["filete_fino_pt"]["alvo"])

        # folio na borda externa, dentro da margem inferior
        pt_f = esc["folio"]["alvo"]
        s = str(nr)
        w = fontes["bold"].text_length(s, pt_f)
        externa_dir = t["formato"] == "a4" or nr % 2 == 1
        fx = xr * MM - w if externa_dir else xl * MM
        texto(fx, H - (pe / 2) * MM + pt_f * 0.35, s, "bold", pt_f, cor["titulo"])
    try:
        doc.subset_fonts()  # reduz as 3 fontes inteiras aos glifos usados (precisa de fontTools; sem ele segue inteira)
    except Exception:
        pass
    try:
        doc.save(str(pdf_out), garbage=3, deflate=True)
    finally:
        doc.close()
    return pdf_out
