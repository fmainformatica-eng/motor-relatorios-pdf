"""Testes de nucleo/numeros.py e das checagens do relatorio em nucleo/verificar.py (tipo relatorio).

Tudo FICTICIO e gerado aqui: PDFs de uma pagina A4 deitado criados com pymupdf (fonte base 14, sem Edge)
e HTML minimo em texto. Para cada checagem ha um caso que passa (a base inteira) e um que reprova.
Saida temporaria em nucleo/teste/saida/relatorio_teste/ (ignorada pelo git).

Uso: python nucleo/teste/relatorio_teste.py     (exit 0 = tudo certo, exit 1 = algum caso falhou)
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf

AQUI = Path(__file__).resolve().parent
NUCLEO = AQUI.parent
sys.path.insert(0, str(NUCLEO))
import numeros  # noqa: E402
import verificar  # noqa: E402

MM = 72 / 25.4
W, H = 297 * MM, 210 * MM
SAIDA = AQUI / "saida" / "relatorio_teste"
TRAVESSAO = chr(0x2014)
CHECAGENS = ("travessao", "fonte_corpo", "fonte_miudo", "estouro", "cartao_vazio", "palavra_proibida",
             "codigo_interno", "soma_nao_fecha", "numero_diverge", "canto_reto", "caixa_alta", "texto_em_svg")

falhas, total = [], 0


def confere(nome, condicao, detalhe=""):
    global total
    total += 1
    if not condicao:
        falhas.append(nome)
    print("  %s  %s%s" % ("OK    " if condicao else "FALHOU", nome, ("  -> " + detalhe[:150]) if detalhe and not condicao else ""))


# ---------------------------------------------------------------- fixtures

BASE = [  # (x_mm, y_mm da linha de base, texto, pt)
    (20, 25, "Relatorio de teste com texto de corpo suficientemente longo.", 10),
    (20, 33, "Linha de corpo no limite de oito e meio pontos de fonte.", 8.5),
    (20, 41, "Fonte: tabela de teste", 8),
    (20, 49, "SELO CURTO", 9),
]


def caixa_texto(linhas, x_mm, y_mm, pt):
    """Retangulo (pt) que abraca as linhas empilhadas a partir de (x_mm, y_mm), como o pdf as desenha."""
    f = pymupdf.Font("helv")
    larg = max(f.text_length(t, pt) for t in linhas)
    alt = len(linhas) * pt * 1.4
    return pymupdf.Rect(x_mm * MM, y_mm * MM - f.ascender * pt, x_mm * MM + larg, y_mm * MM - f.ascender * pt + alt - pt * 0.4)


def pdf(nome, extra=(), cartoes=()):
    """PDF A4 deitado com a BASE mais `extra` (x_mm, y_mm, texto, pt) e cartoes [(linhas, x_mm, y_mm, pt, folga_mm)].

    Cada cartao e um retangulo cinza, de linhas retas, com a folga interna de 3 mm em volta do texto
    mais `folga_mm` de altura sobrando embaixo."""
    caminho = SAIDA / (nome + ".pdf")
    doc = pymupdf.open()
    pg = doc.new_page(width=W, height=H)
    for linhas, x, y, pt, sobra in cartoes:
        c = caixa_texto(linhas, x, y, pt)
        pad = verificar.REL_CARTAO_PADDING_MM * MM
        pg.draw_rect(pymupdf.Rect(c.x0 - pad, c.y0 - pad, c.x1 + pad, c.y1 + pad + sobra * MM), color=None, fill=(0.9, 0.93, 0.96))
        for k, t in enumerate(linhas):
            pg.insert_text((x * MM, y * MM + k * pt * 1.4), t, fontname="helv", fontsize=pt)
    for x, y, t, pt in list(BASE) + list(extra):
        if any(ord(c) > 255 for c in t):  # travessao nao existe na fonte base 14: usa a Open Sans do nucleo
            pg.insert_font(fontname="os", fontfile=str(NUCLEO / "fontes" / "OpenSans-Regular.ttf"))
        pg.insert_text((x * MM, y * MM), t, fontname="os" if any(ord(c) > 255 for c in t) else "helv", fontsize=pt)
    doc.save(str(caminho))
    doc.close()
    return caminho


HTML_BASE = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>t</title>
<style>
/* comentario */
.cartao { background: #eef; border-radius: 0; border-left: 4px solid #345; }
.selo { border-radius: 9px; padding: 1px 6px; }
@media print { .cartao { padding: 4mm; } }
</style></head><body>
<div class="cartao"><p>Prazo de <span data-n="prazo">42 dias</span> e depois <span data-n="prazo">42 dias</span>.</p></div>
<span class="selo" style="border-radius: 8px">novo</span>
<p data-soma="total:a,b">Soma conferida.</p>
<svg viewBox="0 0 10 10"><rect width="10" height="10"/></svg>
</body></html>"""


def html(nome, texto=HTML_BASE):
    caminho = SAIDA / (nome + ".html")
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def numeros_json(nome, total_valor=30):
    """numeros.json fictício com fonte real (dados/origem.csv:2) e soma a + b = 30."""
    (SAIDA / "dados").mkdir(parents=True, exist_ok=True)
    (SAIDA / "dados" / "origem.csv").write_text("id,valor\na,10\nb,20\n", encoding="utf-8")
    itens = [{"id": "a", "valor": 10, "formato": "inteiro", "marca": "medido", "fonte": "dados/origem.csv:2"},
             {"id": "b", "valor": 20, "formato": "inteiro", "marca": "estimativa", "fonte": "dados/origem.csv:3"},
             {"id": "total", "valor": total_valor, "formato": "inteiro", "marca": "medido", "fonte": "dados/origem.csv:1"}]
    caminho = SAIDA / (nome + ".json")
    caminho.write_text(json.dumps({"numeros": itens}), encoding="utf-8")
    return caminho


def roda(pdf_path, html_path=None, opcoes=None):
    rel = verificar.checagens_relatorio(pdf_path, html_path, opcoes)
    return {l.split(":")[0].split()[1]: l.split()[0] for l in rel.linhas if l.split()[0] in ("OK", "FALHA")}, rel


def reprova(nome, checagem, pdf_path, html_path=None, opcoes=None, tambem=()):
    """O caso reprova em `checagem` (e so nela, mais as de `tambem`); as outras ficam OK."""
    st, rel = roda(pdf_path, html_path, opcoes)
    ruins = {k for k, v in st.items() if v == "FALHA"}
    confere("reprova %-17s %s" % (checagem, nome), ruins == {checagem, *tambem}, "falhas: %s" % sorted(ruins))


# ---------------------------------------------------------------- numeros.py

def testa_numeros():
    print("numeros.py")
    nj = numeros_json("numeros")
    n = numeros.carregar(nj)
    confere("carregar le 3 numeros", sorted(n) == ["a", "b", "total"])
    mk = lambda v, f, m="medido": numeros.Numero("x", v, f, "", m, "d:1")
    for esperado, num in [("1.234", mk(1234, "inteiro")), ("1.234.567", mk(1234567, "inteiro")), ("3,5", mk(3.5, "decimal")),
                          ("12,25", mk(12.25, "decimal")), ("R$ 1.234", mk(1234, "moeda")), ("R$ 1.234,50", mk(1234.5, "moeda")),
                          ("12%", mk(12, "percentual")), ("12,5%", mk(12.5, "percentual")), ("Sao Paulo", mk("Sao Paulo", "texto")),
                          ("R$ 1.234 (est.)", mk(1234, "moeda", "estimativa")), ("12% (est.)", mk(12, "percentual", "estimativa"))]:
        confere("texto_exibido %r" % esperado, numeros.texto_exibido(num) == esperado, numeros.texto_exibido(num))
    confere("resolver troca {{n:id}} por span",
            numeros.resolver("Prazo {{n:a}} e {{n:b}}.", n) == 'Prazo <span data-n="a">10</span> e <span data-n="b">20 (est.)</span>.')
    try:
        numeros.resolver("x {{n:nao_existe}}", n)
        confere("resolver com id inexistente levanta NumerosErro", False)
    except numeros.NumerosErro as e:
        confere("resolver com id inexistente levanta NumerosErro", "nao_existe" in str(e))
    estrutura = {"t": "{{n:a}}", "l": ["x {{n:b}}", {"k": "{{n:total}}", "n": 3}], "i": 5}
    r = numeros.resolver_estrutura(estrutura, n)
    confere("resolver_estrutura em dict e lista", r["t"] == '<span data-n="a">10</span>' and r["l"][1]["k"] == '<span data-n="total">30</span>' and r["i"] == 5 and r["l"][1]["n"] == 3)
    confere("ids_usados", numeros.ids_usados(estrutura) == {"a", "b", "total"})

    def invalido(titulo, itens, trecho, base_dir=None):
        p = SAIDA / "invalido.json"
        p.write_text(json.dumps({"numeros": itens}), encoding="utf-8")
        try:
            numeros.carregar(p, base_dir)
            confere("carregar reprova " + titulo, False, "nao levantou")
        except numeros.NumerosErro as e:
            confere("carregar reprova " + titulo, trecho in str(e), str(e))

    ok = {"id": "a", "valor": 1, "marca": "medido", "fonte": "dados/origem.csv:2"}
    invalido("sem id", [{k: v for k, v in ok.items() if k != "id"}], "sem id")
    invalido("sem marca", [{k: v for k, v in ok.items() if k != "marca"}], "falta marca")
    invalido("marca invalida", [dict(ok, marca="chute")], "marca 'chute' invalida")
    invalido("sem fonte", [{k: v for k, v in ok.items() if k != "fonte"}], "falta fonte")
    invalido("id repetido", [ok, dict(ok)], "id repetido")
    invalido("fonte sem linha", [dict(ok, fonte="dados/origem.csv")], "fora do formato arquivo:linha")
    invalido("arquivo inexistente", [dict(ok, fonte="dados/nada.csv:1")], "nao abre")
    invalido("linha inexistente", [dict(ok, fonte="dados/origem.csv:99")], "linha 99 nao existe")
    invalido("formato desconhecido", [dict(ok, formato="roman")], "formato 'roman' invalido")
    invalido("valor texto em formato inteiro", [dict(ok, valor="muito", formato="inteiro")], "valor nao numerico")
    p = SAIDA / "invalido.json"
    p.write_text(json.dumps({"numeros": [dict(ok, fonte="origem.csv:2")]}), encoding="utf-8")
    confere("base_dir resolve a fonte", numeros.carregar(p, SAIDA / "dados")["a"].fonte == "origem.csv:2")

    conteudo = SAIDA / "conteudo.json"
    conteudo.write_text(json.dumps({"t": "{{n:a}} e {{n:b}} e {{n:total}}"}), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", str(NUCLEO / "numeros.py")]
    confere("cli passa: exit 0", subprocess.run(cmd + [str(nj), str(conteudo)], capture_output=True, text=True).returncode == 0)
    conteudo.write_text(json.dumps({"t": "{{n:fantasma}}"}), encoding="utf-8")
    r = subprocess.run(cmd + [str(nj), str(conteudo)], capture_output=True, text=True, encoding="utf-8")
    confere("cli reprova id inexistente: exit 1", r.returncode == 1 and "fantasma" in r.stdout, r.stdout)
    p.write_text(json.dumps({"numeros": [dict(ok, marca="chute")]}), encoding="utf-8")
    r = subprocess.run(cmd + [str(p)], capture_output=True, text=True, encoding="utf-8")
    confere("cli reprova marca invalida: exit 1", r.returncode == 1 and "RESULTADO FALHA" in r.stdout, r.stdout)


# ---------------------------------------------------------------- verificar.py, tipo relatorio

def testa_checagens():
    print("verificar.py (relatorio)")
    nj = numeros_json("numeros_ok")
    base_pdf, base_html = pdf("base"), html("base")
    st, rel = roda(base_pdf, base_html, {"numeros": nj})
    confere("base passa em todas as 12 checagens", all(st.get(c) == "OK" for c in CHECAGENS) and not rel.falhou, "\n".join(rel.linhas))
    opc = {"numeros": nj}

    pdf_travessao = pdf("travessao", [(20, 60, "Texto com um travessao %s no meio." % TRAVESSAO, 10)])
    reprova("travessao", "travessao", pdf_travessao, base_html, opc)
    reprova("corpo a 8 pt", "fonte_corpo", pdf("corpo8", [(20, 60, "Linha de corpo longa demais para oito pontos.", 8)]), base_html, opc)
    reprova("rotulo a 7 pt", "fonte_miudo", pdf("miudo7", [(20, 60, "Fonte: dado", 7)]), base_html, opc)
    reprova("corpo a 7 pt reprova as duas", "fonte_miudo", pdf("corpo7", [(20, 60, "Linha de corpo longa demais para sete pontos.", 7)]), base_html, opc, tambem=("fonte_corpo",))
    reprova("cortado pela borda", "estouro", pdf("cortado", [(280, 60, "Texto que passa da borda direita da folha de teste", 10)]), base_html, opc)
    reprova("fora da area util", "estouro", pdf("fora", [(4, 60, "Texto na margem", 10)]), base_html, opc)
    reprova("palavra proibida", "palavra_proibida", pdf("palavra", [(20, 60, "Uma proposta com sinergia entre as areas.", 10)]), base_html, opc)
    reprova("palavra com hifen", "palavra_proibida", pdf("palavra2", [(20, 60, "Uma entrega end-to-end completa.", 10)]), base_html, opc)
    for nome, texto in [("BG-123", "Ver BG-123 no quadro de entregas."), ("TIC-45", "Chamado TIC-45 aberto."),
                        ("D-2026-11-11-537", "Decisao D-2026-11-11-537 vigente."), ("C:/", "Arquivo C:/Eleva/x.txt gerado."),
                        ("hash", "Commit 3fa9c1b2e aplicado.")]:
        reprova("codigo " + nome, "codigo_interno", pdf("cod-" + nome.replace(":", "").replace("/", ""), [(20, 60, texto, 10)]), base_html, opc)
    reprova("caixa alta de 51 caracteres", "caixa_alta", pdf("caixa", [(20, 60, "TEXTO EM MAIUSCULAS COM MAIS DE QUARENTA CARACTERES", 10)]), base_html, opc)

    # cartao: abraca o texto (passa) ou sobra 40 mm embaixo (reprova)
    linhas = ["Titulo do cartao de teste", "Segunda linha do cartao de teste"]
    st, _ = roda(pdf("cartao_cheio", [], [(linhas, 30, 80, 10, 0)]), base_html, opc)
    confere("cartao cheio passa", st["cartao_vazio"] == "OK")
    reprova("cartao com 40 mm vazios", "cartao_vazio", pdf("cartao_vazio", [], [(linhas, 30, 80, 10, 40)]), base_html, opc)
    st, _ = roda(pdf("cartao_vazio_so_pdf", [], [(linhas, 30, 80, 10, 40)]))
    confere("cartao vazio reprova tambem sem HTML", st["cartao_vazio"] == "FALHA")

    # HTML
    reprova("soma que nao fecha", "soma_nao_fecha", base_pdf, base_html, {"numeros": numeros_json("numeros_ruim", 31)})
    confere("soma sem numeros.json reprova", roda(base_pdf, base_html, {"numeros": SAIDA / "nao_existe.json"})[0]["soma_nao_fecha"] == "FALHA")
    reprova("numero repetido diverge", "numero_diverge", base_pdf, html("diverge", HTML_BASE.replace('<span data-n="prazo">42 dias</span>.', '<span data-n="prazo">43 dias</span>.')), opc)
    reprova("raio no cartao", "canto_reto", base_pdf, html("raio", HTML_BASE.replace("border-radius: 0;", "border-radius: 6px;")), opc)
    reprova("raio por estilo inline", "canto_reto", base_pdf, html("raio_inline", HTML_BASE.replace('<div class="cartao">', '<div class="cartao" style="border-radius: 4px">')), opc)
    reprova("borda de 4 px com raio no selo", "canto_reto", base_pdf, html("borda_raio", HTML_BASE.replace(".selo { border-radius: 9px;", ".selo { border-radius: 9px; border-left: 4px solid #000;")), opc)
    reprova("texto em svg", "texto_em_svg", base_pdf, html("svg", HTML_BASE.replace('<rect width="10" height="10"/>', "<text x=\"1\" y=\"5\">R$ 1</text>")), opc)
    st, _ = roda(base_pdf, None, opc)
    confere("sem HTML so avisa (checagens de HTML nao rodam)", "numero_diverge" not in st and all(v == "OK" for v in st.values()))

    # linha de comando
    cmd = [sys.executable, "-X", "utf8", str(NUCLEO / "verificar.py")]
    r = subprocess.run(cmd + [str(base_pdf), "--tipo", "relatorio", "--html", str(base_html), "--numeros", str(nj)], capture_output=True, text=True, encoding="utf-8")
    confere("cli --tipo relatorio passa: exit 0", r.returncode == 0 and r.stdout.strip().endswith("RESULTADO PASSA"), r.stdout[-300:])
    r = subprocess.run(cmd + [str(pdf_travessao), "--tipo", "relatorio"], capture_output=True, text=True, encoding="utf-8")
    confere("cli --tipo relatorio reprova: exit 1", r.returncode == 1 and "FALHA travessao" in r.stdout, r.stdout[-300:])
    r = subprocess.run(cmd + [str(base_pdf)], capture_output=True, text=True, encoding="utf-8")
    confere("sem --formato fora do relatorio segue erro de uso: exit 2", r.returncode == 2, str(r.returncode))


def main():
    shutil.rmtree(SAIDA, ignore_errors=True)
    SAIDA.mkdir(parents=True)
    testa_numeros()
    testa_checagens()
    print("RELATORIO_TESTE %s (%d casos, %d com problema)" % ("PASSA" if not falhas else "FALHA", total, len(falhas)))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
