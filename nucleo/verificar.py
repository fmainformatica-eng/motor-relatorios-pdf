#!/usr/bin/env python
"""Verificador unico de PDF da Eleva Lumina (A4 e A5).

Uso: python verificar.py <pdf> --formato a4|a5 [--tipo documento|folha|caderno]
                         [--max-folhas N] [--html <arquivo.html>]
Saida: uma linha por checagem (OK / FALHA / AVISO) e, no fim, RESULTADO PASSA (exit 0)
ou RESULTADO FALHA (exit 1). Exit 2 para erro de uso. Precisa de pymupdf (python sem -I).

Todo limiar vem dos tokens JSON do design system (TOKENS). As poucas constantes abaixo
nao existem como token e estao nomeadas e justificadas no ponto em que aparecem.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
import sys

try:
    import pymupdf
except ImportError:  # pacote antigo
    import fitz as pymupdf

TOKENS = "C:/Users/felipe.azevedo/.claude/skills/design-system-pdf-lumina/tokens"
CHECAR_CELULAR = str(Path(__file__).resolve().parent / "checar-celular.sh")
BASH_GIT = ("C:/Program Files/Git/bin/bash.exe", "C:/Program Files (x86)/Git/bin/bash.exe")
LARGURA_CELULAR = 375            # largura pedida na ordem do passo 3 do plano
MM = 72 / 25.4                   # unidade fisica, nao limiar
TOL_PAGINA_PT = 1.0              # ordem do plano: tolerancia 1 pt no tamanho da pagina
TOL_LETRA_PT = 0.05              # arredondamento de tamanho de fonte no PDF
TITULO_MIN_PT = 12               # ordem do plano (checagem 8): titulo = Bold >= 12 pt; nao e token
TOL_MARGEM_MM = 1.0              # ordem do plano (defeito 3): tolerancia 1 mm na caixa de texto
TEXTO_CORRIDO_MIN = 40           # ordem do plano (defeito 5a): span com mais de 40 caracteres e texto corrido
CINZA_PALETA_MAX = 0x4d          # ordem do plano (defeito 5b): cinzas ate #4d4d4d valem alem das cores dos tokens (L3)
TRAVESSOES = ("\u2014", "\u2013")  # ordem do Owner: sem travessao


def carregar_tokens(formato):
    def ler(nome):
        with open(os.path.join(TOKENS, nome), encoding="utf-8") as f:
            return json.load(f)
    return ler("base.json"), ler(formato + ".json")


def luminancia(rgb):
    r, g, b = (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def hex_int(h):
    return int(h.lstrip("#"), 16)


class Relatorio:
    def __init__(self):
        self.linhas, self.falhou = [], False

    def ok(self, nome, msg):
        self.linhas.append("OK   %s: %s" % (nome, msg))

    def falha(self, nome, msg):
        self.falhou = True
        self.linhas.append("FALHA %s: %s" % (nome, msg))

    def aviso(self, nome, msg):
        self.linhas.append("AVISO %s: %s" % (nome, msg))

    def checa(self, nome, problemas, msg_ok):
        if problemas:
            self.falha(nome, "; ".join(problemas[:6]) + (" (+%d)" % (len(problemas) - 6) if len(problemas) > 6 else ""))
        else:
            self.ok(nome, msg_ok)


# ---------------------------------------------------------------- extracao

def spans_da_pagina(pagina):
    """Spans com texto visivel: dict(bbox, size, font, color, text)."""
    saida = []
    for b in pagina.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                if s["text"].strip():
                    saida.append({"bbox": tuple(s["bbox"]), "size": s["size"], "font": s["font"],
                                  "color": s["color"], "text": s["text"], "bloco": b["number"]})
    return saida


def retangulos_escuros(pagina, lum_max):
    """Retangulos preenchidos escuros (fundo marinho), onde texto claro pequeno e legitimo."""
    area_pg = pagina.rect.width * pagina.rect.height
    saida = []
    for d in pagina.get_drawings():
        fill = d.get("fill")
        if not fill:
            continue
        rgb = (int(round(fill[0] * 255)) << 16) | (int(round(fill[1] * 255)) << 8) | int(round(fill[2] * 255))
        r = d["rect"]
        if luminancia(rgb) < lum_max and r.width * r.height < area_pg * 0.9:
            saida.append(r)
    return saida


def conteudo_y(pagina, y_rodape):
    """Intervalos verticais ocupados (texto, imagem, desenho), sem fundo de pagina inteira nem rodape."""
    area_pg = pagina.rect.width * pagina.rect.height
    iv = []
    for s in spans_da_pagina(pagina):
        if s["bbox"][1] < y_rodape:
            iv.append((s["bbox"][1], min(s["bbox"][3], y_rodape)))
    for d in pagina.get_drawings():
        r = d["rect"]
        if r.width * r.height >= area_pg * 0.9 or r.y0 >= y_rodape:
            continue
        if not d.get("color") and (not d.get("fill") or min(d["fill"]) >= 0.98):
            continue  # caixa branca sem borda: invisivel, nao ocupa a folha
        iv.append((r.y0, min(r.y1, y_rodape)))
    for im in pagina.get_image_info():
        r = pymupdf.Rect(im["bbox"])
        if r.width * r.height < area_pg * 0.9 and r.y0 < y_rodape:
            iv.append((r.y0, min(r.y1, y_rodape)))
    return sorted(iv)


def maior_faixa_vazia(iv):
    """Maior vao vertical entre intervalos ocupados (interno, entre o primeiro e o ultimo)."""
    maior, fim = 0.0, None
    for a, b in iv:
        if fim is not None and a - fim > maior:
            maior = a - fim
        fim = b if fim is None else max(fim, b)
    return maior


def geometria(fmt, formato, nr, largura_pt):
    """Caixa de texto da pagina nr (1 = primeira) em pt: (x_esq, x_dir, topo, y_fim). A5: espiral a esquerda nas impares."""
    m = fmt["margens"]
    topo = m["topo_mm"]["min"] * MM
    pe = (m["pe_mm"]["min"] if "pe_mm" in m else m["rodape_mm"]["min"]) * MM
    if formato == "a4":
        xl, xr = m["esquerda_mm"]["min"] * MM, largura_pt - m["direita_mm"]["min"] * MM
    else:
        e, x = m["lado_espiral_mm"]["min"] * MM, m["externa_mm"]["min"] * MM
        xl, xr = (e, largura_pt - x) if nr % 2 == 1 else (x, largura_pt - e)
    return xl, xr, topo, pe


def zona(s, topo, y_fim):
    """cab = zona do cabecalho (acima da margem de topo); folio = abaixo do fim da caixa; corpo = o resto."""
    cy = (s["bbox"][1] + s["bbox"][3]) / 2
    return "cab" if cy < topo else ("folio" if cy >= y_fim else "corpo")


def spans_corpo(p, fmt, formato, nr):
    xl, xr, topo, pe = geometria(fmt, formato, nr, p.rect.width)
    y_fim = p.rect.height - pe
    return [s for s in spans_da_pagina(p) if zona(s, topo, y_fim) == "corpo"]


# ---------------------------------------------------------------- checagens

def checa_tamanho(rel, doc, base, fmt):
    pg = fmt["pagina"]
    w, h = pg["largura_mm"] * MM, pg["altura_mm"] * MM
    ruins = []
    for i, p in enumerate(doc, 1):
        r = p.mediabox
        if abs(r.width - w) > TOL_PAGINA_PT or abs(r.height - h) > TOL_PAGINA_PT:
            ruins.append("p%d %.1fx%.1f pt" % (i, r.width, r.height))
    rel.checa("tamanho", ruins, "%d pagina(s) em %.1fx%.1f pt (%gx%g mm)" % (len(doc), w, h, pg["largura_mm"], pg["altura_mm"]))


def checa_fontes(rel, doc):
    vistas, ruins = {}, []
    for i, p in enumerate(doc, 1):
        for xref, ext, tipo, basefont, nome, enc, *_ in p.get_fonts(full=True):
            vistas[(basefont, tipo)] = (ext, i)
    for (basefont, tipo), (ext, pg) in vistas.items():
        sem_prefixo = re.sub(r"^[A-Z]{6}\+", "", basefont or "").replace(" ", "")
        if tipo == "Type3":
            ruins.append("Type3 '%s' (p%d)" % (basefont or "sem nome", pg))
        elif not sem_prefixo:
            ruins.append("fonte sem nome (p%d)" % pg)
        elif not sem_prefixo.startswith("OpenSans"):
            ruins.append("fonte fora da familia: %s (p%d)" % (basefont, pg))
        elif not ext or ext == "n/a":
            ruins.append("%s nao embutida (p%d)" % (basefont, pg))
    nomes = sorted(set(b for b, _ in vistas))
    rel.checa("fontes", ruins, "so OpenSans embutida (%s)" % ", ".join(nomes))


def checa_letra(rel, doc, base, fmt, formato):
    pisos = [v["piso"] for v in base["escala"].values() if isinstance(v, dict) and "piso" in v]
    piso = min(pisos)
    papel = base["cores"]["texto_pequeno"]["papel"]
    limiar = float(re.search(r"abaixo de (\d+(?:[.,]\d+)?) pt", papel).group(1).replace(",", "."))
    cinza = hex_int(base["cores"]["texto_pequeno"]["hex"])
    lum_cinza = luminancia(cinza)
    lum_escuro = luminancia(hex_int(base["cores"]["texto_pequeno"]["hex"]))  # fundo "escuro": mais escuro que o cinza do texto
    menor, onde = 1e9, None
    claros, abaixo = [], []
    for i, p in enumerate(doc, 1):
        escuros = retangulos_escuros(p, lum_escuro)
        for s in spans_da_pagina(p):
            if s["size"] < menor:
                menor, onde = s["size"], (i, s["text"][:20])
            if s["size"] < piso - TOL_LETRA_PT:
                abaixo.append("p%d %.1f pt '%s'" % (i, s["size"], s["text"][:15]))
            if s["size"] < limiar - TOL_LETRA_PT and luminancia(s["color"]) > lum_cinza + 0.5:
                cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
                if not any(r.contains(pymupdf.Point(cx, cy)) for r in escuros):
                    claros.append("p%d #%06x %.1f pt '%s'" % (i, s["color"], s["size"], s["text"][:15]))
    corpo_piso = base["escala"]["corpo"]["piso"]
    # tamanhos legitimos abaixo do piso do corpo: so os papeis nao corpo (legenda, fonte, cabecalho...) no alvo ou minimo do token
    papeis = set()
    for nome, e in list(base["escala"].items()) + [(k, v) for k, v in (fmt.get("escala_override") or {}).items() if isinstance(v, dict)]:
        if nome != "corpo" and isinstance(e, dict) and e.get("piso", 99) < corpo_piso:
            papeis.update(e[k] for k in ("alvo", "min") if k in e and e[k] < corpo_piso)
    corrido = []
    for i, p in enumerate(doc, 1):
        for s in spans_corpo(p, fmt, formato, i):
            if len(s["text"].strip()) > TEXTO_CORRIDO_MIN and s["size"] < corpo_piso - TOL_LETRA_PT \
                    and not any(abs(s["size"] - v) <= TOL_LETRA_PT for v in papeis):
                corrido.append("p%d %.1f pt '%s'" % (i, s["size"], s["text"][:15]))
    rel.checa("corpo_minimo", ["%d span(s) de texto corrido abaixo de %g pt (L1), ex.: %s" % (len(corrido), corpo_piso, "; ".join(corrido[:3]))] if corrido else [],
              "texto corrido (> %d caracteres) a %g pt ou mais, ou em papel de legenda/fonte do token" % (TEXTO_CORRIDO_MIN, corpo_piso))
    paleta = {hex_int(v["hex"]) for v in base["cores"].values() if isinstance(v, dict) and "hex" in v}
    fora = {}
    for i, p in enumerate(doc, 1):
        for s in spans_da_pagina(p):
            c = s["color"]
            cinza_ok = (c >> 16) == ((c >> 8) & 255) == (c & 255) and (c & 255) <= CINZA_PALETA_MAX
            if c not in paleta and not cinza_ok:
                fora.setdefault(c, "p%d '%s'" % (i, s["text"][:15]))
    rel.checa("cor_paleta", ["texto #%06x fora da paleta (L3), ex.: %s" % (c, ex) for c, ex in fora.items()],
              "todo texto na paleta dos tokens ou em cinza ate #%02x%02x%02x" % ((CINZA_PALETA_MAX,) * 3))
    if abaixo:
        rel.falha("letra_minima", "menor letra %.2f pt abaixo do piso %g pt (%d spans; ex.: %s)" % (menor, piso, len(abaixo), "; ".join(abaixo[:3])))
    else:
        rel.ok("letra_minima", "menor letra %.2f pt >= piso %g pt" % (menor, piso))
    rel.checa("cor_texto_pequeno", ["%d span(s) abaixo de %g pt mais claros que #%06x, ex.: %s" % (len(claros), limiar, cinza, "; ".join(claros[:3]))] if claros else [],
              "todo texto abaixo de %g pt em #%06x ou mais escuro" % (limiar, cinza))


def checa_travessao(rel, doc):
    achados = []
    for i, p in enumerate(doc, 1):
        t = p.get_text()
        for c in TRAVESSOES:
            if c in t:
                achados.append("p%d U+%04X x%d" % (i, ord(c), t.count(c)))
    rel.checa("travessao", achados, "nenhum travessao")


def checa_ocupacao(rel, doc, base, fmt, formato, tipo):
    oc = fmt["ocupacao_maxima_de_branco"]
    meio, fim = oc["meio_de_capitulo"]["max_pct"], oc["fim_de_capitulo"]["max_pct"]
    m = fmt["margens"]
    topo = m["topo_mm"]["min"] * MM
    # fim da area util: no A5 o pe inclui linha de fonte e folio; no A4 vale a distancia do rodape ate a borda
    pe_mm = m["pe_mm"]["min"] if "pe_mm" in m else m["rodape_mm"]["min"]
    faixa_max = oc.get("faixa_interna_vazia_mm", {}).get("max")
    n = len(doc)
    pct_ruins, avisos, faixa_ruins, medidas = [], [], [], []
    for i, p in enumerate(doc, 1):
        h = p.rect.height
        y_rodape = h - pe_mm * MM
        util = y_rodape - topo
        iv = conteudo_y(p, y_rodape)
        if not iv:
            pct_ruins.append("p%d sem conteudo" % i)
            continue
        fim_conteudo = max(b for _, b in iv)
        sobra = max(0.0, y_rodape - fim_conteudo)
        pct = 100 * sobra / util
        limite = fim if i == n else meio
        faixa = maior_faixa_vazia(iv) / MM
        medidas.append("p%d %.0f%%/%.0fmm" % (i, pct, faixa))
        if pct > limite:
            (avisos if tipo == "folha" else pct_ruins).append("p%d branco no pe %.1f%% > %g%%" % (i, pct, limite))
        if formato == "a5" and faixa_max is not None and faixa > faixa_max:
            faixa_ruins.append("p%d faixa interna vazia %.1f mm > %g mm" % (i, faixa, faixa_max))
    resumo = "branco no pe/maior faixa interna: " + ", ".join(medidas[:12]) + (" ..." if len(medidas) > 12 else "")
    rel.checa("ocupacao", pct_ruins, "limites meio %g%% e fim %g%% respeitados (%s)" % (meio, fim, resumo))
    for a in avisos:
        rel.aviso("ocupacao", a + " (tipo folha: so aviso)")
    if formato == "a5":
        rel.checa("faixa_interna", faixa_ruins, "faixa interna vazia <= %g mm" % faixa_max)


def checa_sobreposicao(rel, doc):
    ruins = []
    for i, p in enumerate(doc, 1):
        sp = spans_da_pagina(p)
        r = p.rect
        for s in sp:
            b = s["bbox"]
            if b[0] < r.x0 - 1 or b[1] < r.y0 - 1 or b[2] > r.x1 + 1 or b[3] > r.y1 + 1:
                ruins.append("p%d fora da pagina '%s'" % (i, s["text"][:15]))
        # caixas encolhidas (20% na vertical, 0,5 pt na horizontal) para ignorar entrelinha justa e vizinhos na mesma linha
        cx = []
        for s in sp:
            x0, y0, x1, y1 = s["bbox"]
            dy = (y1 - y0) * 0.2
            cx.append((x0 + 0.5, y0 + dy, x1 - 0.5, y1 - dy, s))
        for a in range(len(cx)):
            for b in range(a + 1, len(cx)):
                A, B = cx[a], cx[b]
                w = min(A[2], B[2]) - max(A[0], B[0])
                hh = min(A[3], B[3]) - max(A[1], B[1])
                if w > 0 and hh > 0:
                    menor = min((A[2] - A[0]) * (A[3] - A[1]), (B[2] - B[0]) * (B[3] - B[1])) or 1
                    if w * hh / menor > 0.1:
                        ruins.append("p%d '%s' sobre '%s'" % (i, A[4]["text"][:12], B[4]["text"][:12]))
    rel.checa("sobreposicao", ruins, "nenhum span sobreposto nem fora da pagina")


def folios(doc, fmt):
    """Numero isolado no pe de cada pagina: lista (pagina, numero, x_centro) ou None."""
    m = fmt["margens"]
    pe_mm = m["pe_mm"]["min"] if "pe_mm" in m else m["rodape_mm"]["min"]
    saida = []
    for i, p in enumerate(doc, 1):
        y = p.rect.height - pe_mm * MM
        achados = [s for s in spans_da_pagina(p) if s["bbox"][1] >= y and re.fullmatch(r"\d{1,4}", s["text"].strip())]
        if achados:
            s = max(achados, key=lambda s: s["bbox"][1])
            saida.append((i, int(s["text"].strip()), (s["bbox"][0] + s["bbox"][2]) / 2, p.rect.width))
    return saida


def checa_folio(rel, doc, fmt, formato):
    fs = folios(doc, fmt)
    tem = {pg for pg, *_ in fs}
    ruins = ["p%d sem folio" % i for i in range(1, len(doc) + 1) if i not in tem]
    for k, (pg, num, cx, w) in enumerate(fs):
        if k and (pg != fs[k - 1][0] + 1 or num != fs[k - 1][1] + 1):
            ruins.append("p%d folio %d depois de p%d folio %d" % (pg, num, fs[k - 1][0], fs[k - 1][1]))
        if formato == "a5":
            direita = cx > w / 2
            if (num % 2 == 1) != direita:
                ruins.append("p%d folio %d %s (deveria ficar a %s)" % (pg, num, "a direita" if direita else "a esquerda", "direita" if num % 2 else "esquerda"))
    rel.checa("folio", ruins, "folio em todas as %d pagina(s), %d a %d em sequencia%s" % (len(doc), fs[0][1] if fs else 0, fs[-1][1] if fs else 0, "; A5: impar a direita, par a esquerda" if formato == "a5" else ""))


def checa_cabecalho(rel, doc, fmt, formato):
    """L10: cabecalho (ELEVA) em toda pagina, so no topo, acima da margem de topo. Nao ha capa nem contracapa nestes templates."""
    ruins = []
    for i, p in enumerate(doc, 1):
        xl, xr, topo, pe = geometria(fmt, formato, i, p.rect.width)
        if not any(s["text"].strip() == "ELEVA" and zona(s, topo, p.rect.height - pe) == "cab" for s in spans_da_pagina(p)):
            ruins.append("p%d sem cabecalho (ELEVA) acima da margem de topo" % i)
    rel.checa("cabecalho", ruins, "cabecalho em todas as %d pagina(s)" % len(doc))


def checa_margem(rel, doc, fmt, formato):
    """L8: todo span de texto fora do cabecalho e do folio fica dentro da caixa de texto dos tokens (tolerancia 1 mm)."""
    tol, ruins = TOL_MARGEM_MM * MM, []
    for i, p in enumerate(doc, 1):
        xl, xr, topo, pe = geometria(fmt, formato, i, p.rect.width)
        y_fim = p.rect.height - pe
        for s in spans_corpo(p, fmt, formato, i):
            x0, y0, x1, y1 = s["bbox"]
            if x0 < xl - tol or x1 > xr + tol or y0 < topo - tol or y1 > y_fim + tol:
                ruins.append("p%d '%s' x %.1f a %.1f mm (caixa %.1f a %.1f), y %.1f a %.1f mm (caixa %.1f a %.1f)" % (
                    i, s["text"][:12], x0 / MM, x1 / MM, xl / MM, xr / MM, y0 / MM, y1 / MM, topo / MM, y_fim / MM))
    rel.checa("margem", ruins, "todo texto dentro da caixa dos tokens (tolerancia %g mm)" % TOL_MARGEM_MM)


def eh_titulo(bloco_spans):
    return all(("Bold" in s["font"] and "SemiBold" not in s["font"]) and s["size"] >= TITULO_MIN_PT for s in bloco_spans)


def checa_quebra(rel, doc, fmt, formato):
    n = len(doc)
    ruins = []
    for i, p in enumerate(doc, 1):
        corpo = spans_corpo(p, fmt, formato, i)  # sem cabecalho nem folio
        blocos = {}
        for s in corpo:
            blocos.setdefault(s["bloco"], []).append(s)
        if len(blocos) < 2:
            ruins.append("p%d pagina so com uma frase (%d bloco(s) de texto)" % (i, len(blocos)))
            continue
        if i < n:
            ultimo = max(blocos.values(), key=lambda b: max(s["bbox"][3] for s in b))
            if eh_titulo(ultimo):
                ruins.append("p%d titulo orfao '%s'" % (i, " ".join(s["text"] for s in ultimo)[:30]))
    rel.checa("quebra", ruins, "sem titulo orfao nem pagina de uma frase")


def checa_max_folhas(rel, doc, maximo):
    if len(doc) > maximo:
        rel.falha("max_folhas", "%d paginas > %d" % (len(doc), maximo))
    else:
        rel.ok("max_folhas", "%d paginas <= %d" % (len(doc), maximo))


def bash_git():
    for c in BASH_GIT:
        if os.path.exists(c):
            return c
    return shutil.which("bash")


def checa_html(rel, html):
    bash = bash_git()
    if not bash:
        rel.falha("celular", "bash nao encontrado")
        return
    try:
        r = subprocess.run([bash, CHECAR_CELULAR, html.replace("\\", "/"), str(LARGURA_CELULAR)],
                           capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        rel.falha("celular", "checar-celular.sh passou de 240 s")
        return
    saida = (r.stdout or "").strip().splitlines()
    ruins = []
    if r.returncode != 0 or not saida:
        ruins.append("script saiu com codigo %d: %s" % (r.returncode, (r.stdout + r.stderr).strip()[:120]))
    for l in saida:
        m = re.match(r"scrollW=(\d+) W=(\d+)", l)
        if m and int(m.group(1)) > int(m.group(2)):
            ruins.append("rolagem lateral (%s)" % l)
        elif l.startswith(("SAI ", "CORTA ")):
            ruins.append(l[:70])
        elif l.startswith(("sem resultado", "erro")):
            ruins.append(l)
    rel.checa("celular", ruins, "sem rolagem lateral, SAI nem CORTA a %d px (%s)" % (LARGURA_CELULAR, saida[0] if saida else "?"))


# ---------------------------------------------------------------- principal

def main(argv=None):
    ap = argparse.ArgumentParser(description="Verificador unico de PDF Eleva Lumina")
    ap.add_argument("pdf")
    ap.add_argument("--formato", required=True, choices=["a4", "a5"])
    ap.add_argument("--tipo", default="documento", choices=["documento", "folha", "caderno"])
    ap.add_argument("--max-folhas", type=int)
    ap.add_argument("--html")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    base, fmt = carregar_tokens(a.formato)
    doc = pymupdf.open(a.pdf)
    rel = Relatorio()
    checa_tamanho(rel, doc, base, fmt)
    checa_fontes(rel, doc)
    checa_letra(rel, doc, base, fmt, a.formato)
    checa_travessao(rel, doc)
    checa_ocupacao(rel, doc, base, fmt, a.formato, a.tipo)
    checa_sobreposicao(rel, doc)
    checa_folio(rel, doc, fmt, a.formato)
    checa_cabecalho(rel, doc, fmt, a.formato)
    checa_margem(rel, doc, fmt, a.formato)
    checa_quebra(rel, doc, fmt, a.formato)
    if a.max_folhas is not None:
        checa_max_folhas(rel, doc, a.max_folhas)
    if a.html:
        checa_html(rel, a.html)
    print("\n".join(rel.linhas))
    print("RESULTADO FALHA" if rel.falhou else "RESULTADO PASSA")
    return 1 if rel.falhou else 0


if __name__ == "__main__":
    sys.exit(main())
