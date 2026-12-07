#!/usr/bin/env python
"""Verificador unico de PDF da Eleva Lumina (A4 e A5).

Uso: python verificar.py <pdf> --formato a4|a5 [--tipo documento|folha|caderno]
                         [--max-folhas N] [--html <arquivo.html>]
     python verificar.py <pdf> --tipo relatorio [--html <arquivo.html>] [--numeros numeros.json]
                         [--regras regras.json] [--max-folhas N]   (relatorio A4 deitado: --formato nao se aplica)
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
from html.parser import HTMLParser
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


# ---------------------------------------------------------------- relatorio (A4 deitado)
# Limiares do relatorio de oportunidade. Nao ha token para este tipo; cada valor abaixo vem da banca
# do plano motor-relatorios e pode ser trocado por chave em `opcoes` de checagens_relatorio.

REGRAS_RELATORIO = Path(__file__).resolve().parent / "relatorio_regras.json"
REL_CORPO_MIN_PT = 8.5           # banca: texto de corpo nao desce de 8,5 pt
REL_MIUDO_MIN_PT = 7.5           # banca: nenhum texto, nem legenda ou fonte, desce de 7,5 pt
REL_CORPO_MIN_CHARS = 30         # linha com 30 caracteres ou mais e texto de corpo; abaixo disso e rotulo ou numero
REL_MARGEM_MM = 10               # area util = folha menos 10 mm em cada lado (sem token para este tipo)
REL_TOL_BORDA_MM = 1.0           # mesma tolerancia de 1 mm da checagem de margem
REL_CAIXA_ALTA_MAX = 40          # banca: maiuscula so ate 40 caracteres seguidos
REL_CARTAO_VAZIO_MAX = 0.15      # banca: cartao com mais de 15% da area util sem texto reprova
REL_CARTAO_PADDING_MM = 3        # respiro interno do cartao, que nao conta como vazio
REL_CARTAO_MIN_MM = 15           # retangulo menor que isto (em largura ou altura) e barra ou marca, nao cartao
REL_CARTAO_MAX_PAGINA = 0.6      # retangulo com mais de 60% da folha e fundo, nao cartao
REL_BORDA_RETA_PX = 3            # borda lateral ou superior de 3 px ou mais com raio e falha
PX = {"px": 1.0, "pt": 96 / 72, "mm": 96 / 25.4, "em": 16.0, "rem": 16.0}
RE_RAIO = re.compile(r"^border(?:-(?:top|bottom)-(?:left|right))?-radius$")
RE_SELO = re.compile(r"\.selo(?![\w-])")


def linhas_relatorio(pagina):
    """Linhas de texto da pagina, inclusive o que passa da borda (sem o recorte da mediabox do pymupdf).

    Cada linha: dict(bbox, text, size = menor corpo da linha, bloco, spans = [(bbox, size, text)])."""
    flags = pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_MEDIABOX_CLIP
    saida = []
    for b in pagina.get_text("dict", flags=flags)["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            spans = [(tuple(s["bbox"]), s["size"], s["text"]) for s in l["spans"] if s["text"].strip()]
            if spans:
                saida.append({"bbox": tuple(l["bbox"]), "text": "".join(s[2] for s in spans), "size": min(s[1] for s in spans),
                              "bloco": b["number"], "spans": spans})
    return saida


def ler_regras(caminho=None):
    with open(caminho or REGRAS_RELATORIO, encoding="utf-8") as f:
        return json.load(f)


class VarreduraHtml(HTMLParser):
    """Uma passada no HTML do relatorio: svg com <text>, data-soma, textos de data-n, classes cartao e CSS."""

    VAZIOS = {"br", "img", "hr", "meta", "link", "input", "col", "area", "base", "source", "wbr", "path", "rect", "circle", "line", "polyline", "polygon", "ellipse", "use", "stop"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.svg = 0
        self.texto_em_svg = 0
        self.somas = []          # strings id_total:id1,id2
        self.numeros = {}        # id -> lista de textos
        self.cartoes = 0
        self.css = []            # blocos <style>
        self.estilos = []        # (tag, classes, style inline)
        self._abertos = []       # [id, tag, profundidade, buffer]
        self._em = None          # style ou script aberto

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("style", "script"):
            self._em = tag
            if tag == "style":
                self.css.append("")
        if tag == "svg":
            self.svg += 1
        elif tag == "text" and self.svg:
            self.texto_em_svg += 1
        classes = (a.get("class") or "").split()
        if "cartao" in classes:
            self.cartoes += 1
        if a.get("data-soma"):
            self.somas.append(a["data-soma"])
        if a.get("style"):
            self.estilos.append((tag, classes, a["style"]))
        for ab in self._abertos:
            if ab[1] == tag and tag not in self.VAZIOS:
                ab[2] += 1
        if a.get("data-n") and tag not in self.VAZIOS:
            self._abertos.append([a["data-n"], tag, 1, []])

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self._em = None
        if tag == "svg" and self.svg:
            self.svg -= 1
        for ab in list(self._abertos):
            if ab[1] == tag:
                ab[2] -= 1
                if ab[2] == 0:
                    self.numeros.setdefault(ab[0], []).append(re.sub(r"\s+", " ", "".join(ab[3])).strip())
                    self._abertos.remove(ab)

    def handle_data(self, data):
        if self._em == "style":
            self.css[-1] += data
        elif self._em is None:
            for ab in self._abertos:
                ab[3].append(data)


def _px(valor):
    """Primeira dimensao de um valor CSS em px (0 se nao houver)."""
    m = re.search(r"(\d*\.?\d+)\s*(px|pt|mm|rem|em)?", valor)
    return float(m.group(1)) * PX.get(m.group(2) or "px", 1.0) if m else 0.0


def _declaracoes(corpo):
    for d in corpo.split(";"):
        if ":" in d:
            n, v = d.split(":", 1)
            yield n.strip().lower(), v.strip().lower()


def _borda_grossa_px(nome, valor):
    """Maior espessura em px que a declaracao da a borda superior, esquerda ou direita (0 se nao der)."""
    if nome in ("border", "border-top", "border-left", "border-right", "border-top-width", "border-left-width", "border-right-width"):
        return _px(valor) if "none" not in valor.split()[:3] else 0.0
    if nome == "border-width":
        t = valor.split()
        idx = {1: [0], 2: [0, 1], 3: [0, 1], 4: [0, 1, 3]}.get(len(t), [])
        return max([_px(t[i]) for i in idx] or [0.0])
    return 0.0


def _problemas_css(seletores, corpo):
    """Problemas de canto reto de uma regra: seletores em texto, corpo com as declaracoes."""
    raio, grossa = False, 0.0
    for n, v in _declaracoes(corpo):
        if RE_RAIO.match(n) and any(float(x) > 0 for x in re.findall(r"\d*\.?\d+", v)):
            raio = True
        grossa = max(grossa, _borda_grossa_px(n, v))
    ruins = []
    if raio:
        fora = [s.strip() for s in seletores.split(",") if s.strip() and not RE_SELO.search(re.split(r"[\s>+~]+", s.strip())[-1])]
        if fora:
            ruins.append("border-radius fora de .selo em '%s'" % ", ".join(fora)[:50])
        if grossa >= REL_BORDA_RETA_PX:
            ruins.append("borda de %.0f px com raio em '%s'" % (grossa, seletores.strip()[:40]))
    return ruins


def checa_canto_reto(rel, varredura):
    ruins = []
    for css in varredura.css:
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        for seletores, corpo in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            ruins += _problemas_css(seletores, corpo)
    for tag, classes, estilo in varredura.estilos:
        sel = "<%s%s>" % (tag, "." + ".".join(classes) if classes else "")
        ruins += _problemas_css(".selo" if "selo" in classes else sel, estilo)
    rel.checa("canto_reto", ruins, "sem border-radius fora de .selo e sem borda de %d px ou mais com raio" % REL_BORDA_RETA_PX)


def checa_numero_diverge(rel, varredura):
    ruins = ["data-n=%s com %d textos: %s" % (i, len(set(t)), " | ".join(sorted(set(t)))[:50])
             for i, t in varredura.numeros.items() if len(set(t)) > 1]
    total = sum(len(t) for t in varredura.numeros.values())
    rel.checa("numero_diverge", ruins, "%d numero(s) em %d aparicao(oes), cada um com um texto so" % (len(varredura.numeros), total))


def checa_soma(rel, varredura, html_path, opcoes):
    if not varredura.somas:
        rel.ok("soma_nao_fecha", "nenhuma soma declarada (data-soma)")
        return
    cand = opcoes.get("numeros") or (Path(html_path).parent / "numeros.json")
    if not Path(cand).exists():
        rel.falha("soma_nao_fecha", "ha data-soma e o numeros.json nao foi achado (%s)" % Path(cand).name)
        return
    import numeros
    try:
        n = numeros.carregar(cand, opcoes.get("base_dir"), validar_fontes=False)
    except numeros.NumerosErro as e:
        rel.falha("soma_nao_fecha", "numeros.json invalido: %s" % "; ".join(e.erros[:2]))
        return
    ruins = []
    for decl in varredura.somas:
        total, _, parcelas = decl.partition(":")
        ids = [x.strip() for x in parcelas.split(",") if x.strip()]
        faltam = [i for i in [total.strip()] + ids if i not in n]
        if not total.strip() or not ids:
            ruins.append("data-soma '%s' fora do formato id_total:id1,id2" % decl[:30])
        elif faltam:
            ruins.append("data-soma '%s' cita id que nao existe: %s" % (decl[:30], ", ".join(faltam)))
        elif not all(isinstance(n[i].valor, (int, float)) for i in [total.strip()] + ids):
            ruins.append("data-soma '%s' com valor nao numerico" % decl[:30])
        else:
            soma = sum(n[i].valor for i in ids)
            if abs(soma - n[total.strip()].valor) > 1e-9 * max(1.0, abs(soma)):
                ruins.append("%s: soma das parcelas %g, total %g" % (total.strip(), soma, n[total.strip()].valor))
    rel.checa("soma_nao_fecha", ruins, "%d soma(s) conferida(s) contra o numeros.json" % len(varredura.somas))


def _retangulos_cartao(pagina, com_borda):
    """Retangulos de cartao do PDF: so linhas retas, preenchidos (ou com borda, se o HTML declara .cartao)."""
    area_pg = pagina.rect.width * pagina.rect.height
    minimo = REL_CARTAO_MIN_MM * MM
    vistos, saida = set(), []
    for d in pagina.get_drawings():
        r = d["rect"]
        fill, borda = d.get("fill"), d.get("color")
        if not d["items"] or any(it[0] not in ("re", "l", "qu") for it in d["items"]) or len(d["items"]) > 5:
            continue
        visivel = (fill and min(fill) < 0.98) or borda if com_borda else (fill and (min(fill) < 0.98 or borda))
        if not visivel or r.width < minimo or r.height < minimo or r.width * r.height > area_pg * REL_CARTAO_MAX_PAGINA:
            continue
        chave = tuple(round(v / 1.5) for v in (r.x0, r.y0, r.x1, r.y1))
        if chave not in vistos:
            vistos.add(chave)
            saida.append(r)
    return saida


def checa_cartao_vazio(rel, doc, com_borda, limite, pad_pt):
    ruins, n = [], 0
    for i, p in enumerate(doc, 1):
        linhas = linhas_relatorio(p)
        for r in _retangulos_cartao(p, com_borda):
            n += 1
            interno = pymupdf.Rect(r.x0 + pad_pt, r.y0 + pad_pt, r.x1 - pad_pt, r.y1 - pad_pt)
            if interno.is_empty:
                continue
            dentro = [pymupdf.Rect(l["bbox"]) for l in linhas if r.contains(pymupdf.Point((l["bbox"][0] + l["bbox"][2]) / 2, (l["bbox"][1] + l["bbox"][3]) / 2))]
            ocupado = 0.0
            if dentro:
                caixa = dentro[0]
                for b in dentro[1:]:
                    caixa |= b
                caixa &= interno
                ocupado = 0.0 if caixa.is_empty else caixa.width * caixa.height
            vazio = 1 - ocupado / (interno.width * interno.height)
            if vazio > limite:
                ruins.append("p%d cartao %.0fx%.0f mm com %.0f%% sem texto" % (i, r.width / MM, r.height / MM, 100 * vazio))
    rel.checa("cartao_vazio", ruins, "%d cartao(oes) com no maximo %g%% da area interna sem texto" % (n, 100 * limite))


def checa_estouro(rel, doc, margem_mm):
    tol, ruins = REL_TOL_BORDA_MM * MM, []
    for i, p in enumerate(doc, 1):
        r, m = p.rect, margem_mm * MM
        for l in linhas_relatorio(p):
            for (x0, y0, x1, y1), _, t in l["spans"]:
                if x0 < r.x0 - 0.5 or y0 < r.y0 - 0.5 or x1 > r.x1 + 0.5 or y1 > r.y1 + 0.5:
                    ruins.append("p%d cortado pela borda da folha '%s'" % (i, t[:15]))
                elif x0 < r.x0 + m - tol or y0 < r.y0 + m - tol or x1 > r.x1 - m + tol or y1 > r.y1 - m + tol:
                    ruins.append("p%d fora da area util '%s'" % (i, t[:15]))
    rel.checa("estouro", ruins, "todo texto dentro da area util (folha menos %g mm, tolerancia %g mm)" % (margem_mm, REL_TOL_BORDA_MM))


def checa_codigo_interno(rel, texto, prefixos):
    padroes = [
        ("codigo", r"(?<![\w-])(?:%s)-\d+(?:-\d+)*(?!\w)" % "|".join(re.escape(x) for x in prefixos)),
        ("caminho", r"(?<![A-Za-z])[A-Za-z]:[\\/]"),
        ("hash", r"(?<!\w)(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?!\w)"),
    ]
    achados = []
    for nome, pad in padroes:
        for m in re.finditer(pad, texto):
            achados.append("%s '%s'" % (nome, m.group(0)[:20]))
    rel.checa("codigo_interno", achados, "nenhum codigo interno, caminho ou hash no texto")


def checa_palavra_proibida(rel, texto, palavras):
    achados = []
    for w in palavras:
        pad = r"(?<!\w)" + r"\s+".join(re.escape(x) for x in w.split()) + r"\w*"
        n = len(re.findall(pad, texto, flags=re.I))
        if n:
            achados.append("'%s' x%d" % (w, n))
    rel.checa("palavra_proibida", achados, "nenhuma das %d palavras da lista" % len(palavras))


def checagens_relatorio(pdf_path, html_path=None, opcoes=None, rel=None):
    """Checagens do relatorio de oportunidade (A4 deitado). Devolve o Relatorio (linhas, falhou).

    opcoes (todas opcionais): margem_mm, corpo_min_pt, miudo_min_pt, corpo_min_chars, caixa_alta_max,
    cartao_vazio_max, cartao_padding_mm, regras (json de palavras e prefixos), numeros (numeros.json
    da checagem de soma), base_dir. As de HTML (soma, numero_diverge, canto_reto, texto_em_svg) so
    rodam com html_path."""
    o = opcoes or {}
    rel = rel or Relatorio()
    regras = ler_regras(o.get("regras"))
    doc = pymupdf.open(str(pdf_path))
    corpo_min = o.get("corpo_min_pt", REL_CORPO_MIN_PT)
    miudo_min = o.get("miudo_min_pt", REL_MIUDO_MIN_PT)
    chars = o.get("corpo_min_chars", REL_CORPO_MIN_CHARS)
    ruins_corpo, ruins_miudo, caixa_alta = [], [], []
    for i, p in enumerate(doc, 1):
        blocos = {}
        for l in linhas_relatorio(p):
            if len(l["text"].strip()) >= chars and l["size"] < corpo_min - TOL_LETRA_PT:
                ruins_corpo.append("p%d %.1f pt '%s'" % (i, l["size"], l["text"][:18]))
            for _, tam, t in l["spans"]:
                if tam < miudo_min - TOL_LETRA_PT:
                    ruins_miudo.append("p%d %.1f pt '%s'" % (i, tam, t[:15]))
            blocos.setdefault(l["bloco"], []).append(l["text"].strip())
        for b in blocos.values():
            t = " ".join(b)
            if len(t) > o.get("caixa_alta_max", REL_CAIXA_ALTA_MAX) and t.isupper():
                caixa_alta.append("p%d '%s'" % (i, t[:22]))
    checa_travessao(rel, doc)
    rel.checa("fonte_corpo", ruins_corpo, "texto de corpo (linha de %d caracteres ou mais) a %g pt ou mais" % (chars, corpo_min))
    rel.checa("fonte_miudo", ruins_miudo, "nenhum texto abaixo de %g pt" % miudo_min)
    checa_estouro(rel, doc, o.get("margem_mm", REL_MARGEM_MM))
    html = None
    if html_path:
        try:
            html = Path(html_path).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            rel.falha("html", "nao abre %s (%s)" % (Path(html_path).name, e.strerror))
    varredura = VarreduraHtml()
    if html is not None:
        varredura.feed(html)
    checa_cartao_vazio(rel, doc, varredura.cartoes > 0, o.get("cartao_vazio_max", REL_CARTAO_VAZIO_MAX),
                       o.get("cartao_padding_mm", REL_CARTAO_PADDING_MM) * MM)
    texto = re.sub(r"\s+", " ", " ".join(p.get_text() for p in doc))
    checa_palavra_proibida(rel, texto, regras["palavras_proibidas"])
    checa_codigo_interno(rel, texto, regras["prefixos_codigo_interno"])
    if html is not None:
        checa_soma(rel, varredura, html_path, o)
        checa_numero_diverge(rel, varredura)
        checa_canto_reto(rel, varredura)
        rel.checa("texto_em_svg", ["%d elemento(s) <text> dentro de <svg>" % varredura.texto_em_svg] if varredura.texto_em_svg else [],
                  "nenhum <text> dentro de <svg>")
    elif not html_path:
        rel.aviso("html", "soma_nao_fecha, numero_diverge, canto_reto e texto_em_svg nao checados (sem --html)")
    rel.checa("caixa_alta", caixa_alta, "nenhum texto em maiuscula com mais de %d caracteres" % o.get("caixa_alta_max", REL_CAIXA_ALTA_MAX))
    return rel


# ---------------------------------------------------------------- principal

def main(argv=None):
    ap = argparse.ArgumentParser(description="Verificador unico de PDF Eleva Lumina")
    ap.add_argument("pdf")
    ap.add_argument("--formato", choices=["a4", "a5"], help="obrigatorio, menos em --tipo relatorio")
    ap.add_argument("--tipo", default="documento", choices=["documento", "folha", "caderno", "relatorio"])
    ap.add_argument("--max-folhas", type=int)
    ap.add_argument("--html")
    ap.add_argument("--numeros", help="so --tipo relatorio: numeros.json da checagem de soma")
    ap.add_argument("--regras", help="so --tipo relatorio: json de palavras proibidas (padrao nucleo/relatorio_regras.json)")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.tipo == "relatorio":
        rel = checagens_relatorio(a.pdf, a.html, {"numeros": a.numeros, "regras": a.regras})
        if a.max_folhas is not None:
            checa_max_folhas(rel, pymupdf.open(a.pdf), a.max_folhas)
        print("\n".join(rel.linhas))
        print("RESULTADO FALHA" if rel.falhou else "RESULTADO PASSA")
        return 1 if rel.falhou else 0
    if not a.formato:
        ap.error("--formato e obrigatorio (menos em --tipo relatorio)")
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
