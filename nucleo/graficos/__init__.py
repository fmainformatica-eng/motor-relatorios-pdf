"""Biblioteca de graficos SVG do nucleo (MAPA-figuras.md, fichas do v11). Um arquivo por grafico nesta pasta.

CONTRATO DO MODULO (cada .py desta pasta, exceto este; a descoberta e automatica, nao ha lista para editar):
  NOME, PERGUNTA, DADO   texto: NOME = nome do arquivo; PERGUNTA = o que o leitor quer saber; DADO = que dado pede
  EXEMPLO                dict JSON-serializavel de demonstracao (FICTICIO; o dado real vem sempre do conteudo)
  css(fmt) -> str        CSS so do grafico ("a4" ou "a5"), so var(--c-...) dos tokens; inclui css_base(fmt)
  html(dados, fmt, largura_mm=None, **opts) -> str   bloco <div class="gr gr-NOME"> com SVG inline;
                         largura padrao = largura util do formato; ValueError claro se o dado nao serve
Regras visuais (v11): sem caixa, borda, cartao nem fundo tingido; UMA cor para o dado (var(--c-titulo)), o resto em
neutro dos tokens; estimativa e contorno vazado; texto em Open Sans nos tamanhos de papel dos tokens (rotulo_desenho,
legenda), nunca abaixo de 7,5 pt; valor do dado sempre visivel no proprio elemento.
Ajudas deste arquivo para os modulos: Tela (largura e tamanhos de letra em mm), paleta (cores e escala dos tokens), tw (largura de texto), num, esc,
validadores (exigir_itens, exigir_texto, exigir_numero), svg, txt, css_base. Desenho em mm: 1 unidade do viewBox = 1 mm.
Tambem expoe: disponiveis(), obter(nome), galeria(fmt, nomes=None), gerar_amostras(pasta, base, nomes=None).
"""
import html as _html
import importlib
import math
import pkgutil
import sys
from pathlib import Path

_NUCLEO = Path(__file__).resolve().parent.parent
if str(_NUCLEO) not in sys.path:
    sys.path.insert(0, str(_NUCLEO))
import tokens  # noqa: E402

esc = _html.escape
PT_MM = 25.4 / 72
_FONTES = _NUCLEO / "fontes"
_PESO = {400: "OpenSans-Regular.ttf", 600: "OpenSans-SemiBold.ttf", 700: "OpenSans-Bold.ttf"}
_fontes = {}


def largura_util_mm(fmt):
    """Largura da caixa de texto do formato (pagina menos margens dos tokens)."""
    t = tokens.carregar(fmt)
    m, w = t["margens"], t["pagina"]["largura_mm"]
    if fmt == "a4":
        return w - m["esquerda_mm"]["alvo"] - m["direita_mm"]["alvo"]
    return w - m["lado_espiral_mm"]["alvo"] - m["externa_mm"]["alvo"]


def tw(txt, fs_mm, peso=400):
    """Largura em mm do texto em Open Sans no peso dado, com fs_mm de corpo de letra."""
    try:
        import pymupdf
        f = _fontes.get(peso)
        if f is None:
            f = _fontes[peso] = pymupdf.Font(fontfile=str(_FONTES / _PESO[peso]))
        return f.text_length(str(txt), fontsize=1) * fs_mm
    except Exception:  # sem pymupdf: media de Open Sans
        return len(str(txt)) * 0.56 * fs_mm


class Tela:
    """Largura de desenho e tamanhos de letra (em mm) vindos dos tokens do formato."""

    def __init__(self, fmt, largura_mm=None):
        if fmt not in ("a4", "a5"):
            raise ValueError("fmt deve ser 'a4' ou 'a5'")
        self.fmt, self.t = fmt, tokens.carregar(fmt)
        w = largura_util_mm(fmt) if largura_mm is None else largura_mm
        if not isinstance(w, (int, float)) or isinstance(w, bool) or w < 40:
            raise ValueError("largura_mm deve ser um numero de pelo menos 40 mm")
        self.W = float(w)
        self.rot = tokens.valor_pt(self.t, "rotulo_desenho") * PT_MM   # rotulo e valor no desenho
        self.leg = tokens.valor_pt(self.t, "legenda") * PT_MM          # eixos e notas
        self.dest = tokens.valor_pt(self.t, "fecho") * PT_MM           # numero de destaque
        self.fio = self.t["espacos"]["filete_fino_pt"]["alvo"] * PT_MM    # filete fino (mm)


def num(v, casas=0, pre="", suf=""):
    """Numero em pt-BR (milhar com ponto, decimal com virgula)."""
    s = f"{abs(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{pre}{'-' if v < 0 and float(s.replace('.', '').replace(',', '.')) != 0 else ''}{s}{suf}"


def casas_de(valores, dados):
    c = dados.get("casas")
    if c is not None:
        if not isinstance(c, int) or isinstance(c, bool) or not 0 <= c <= 3:
            raise ValueError("'casas' deve ser inteiro de 0 a 3")
        return c
    return 0 if all(float(v).is_integer() for v in valores) else 1


def exigir_dict(dados, nome):
    if not isinstance(dados, dict):
        raise ValueError(f"{nome}: dados deve ser um dict")
    return dados


def exigir_itens(dados, chave, nome, minimo=1, maximo=None):
    lst = exigir_dict(dados, nome).get(chave)
    if not isinstance(lst, list) or len(lst) < minimo:
        raise ValueError(f"{nome}: '{chave}' deve ser uma lista com pelo menos {minimo} item(ns); veio {lst!r}")
    if maximo and len(lst) > maximo:
        raise ValueError(f"{nome}: '{chave}' aceita no maximo {maximo} itens; vieram {len(lst)}")
    return lst


def exigir_texto(v, onde):
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{onde}: rotulo faltando ou vazio")
    return v.strip()


def exigir_numero(v, onde, negativo=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f"{onde}: valor deve ser numero finito; veio {v!r}")
    if v < 0 and not negativo:
        raise ValueError(f"{onde}: valor negativo ({v}) nao cabe neste grafico")
    return v


def paleta(fmt):
    """(t, c, pt) do formato, lidos dos tokens: t = tokens completos; c = {nome: hex} das cores; pt = {nome: alvo} da escala.
    Unica fonte de cor e tamanho para os modulos que montam CSS em string (nenhum hex fora dos tokens)."""
    t = tokens.carregar(fmt)
    c = {k: v["hex"] for k, v in t["cores"].items() if isinstance(v, dict) and "hex" in v}
    pt = {k: v["alvo"] for k, v in t["escala"].items() if isinstance(v, dict) and "alvo" in v}
    return t, c, pt


def css_base(fmt):
    """Regras comuns de todo grafico (cores so por token; opacidade para o neutro)."""
    return (
        ".gr{margin:0;break-inside:avoid;}"
        ".gr svg{display:block;max-width:100%;height:auto;overflow:visible;}"
        ".gr text{font-family:'Open Sans';font-variant-numeric:lining-nums;font-kerning:normal;font-synthesis:none;fill:var(--c-texto-pequeno);}"
        ".gr .tv{fill:var(--c-texto);font-weight:600;}"
        ".gr .td{fill:var(--c-titulo);font-weight:700;}"
        ".gr .ts{font-weight:600;}"
        ".gr .dado{fill:var(--c-titulo);}"
        ".gr .neutro{fill:var(--c-texto-pequeno);fill-opacity:.34;}"
        ".gr .neutro2{fill:var(--c-texto-pequeno);fill-opacity:.16;}"
        ".gr .area{fill:var(--c-fundo-cartao);}"
        ".gr .fio{stroke:var(--c-fio);fill:none;}"
        ".gr .vazado{fill:none;stroke:var(--c-titulo);}"
        ".gr .linha-d{fill:none;stroke:var(--c-titulo);stroke-linecap:round;stroke-linejoin:round;}"
        ".gr .linha-n{fill:none;stroke:var(--c-texto-pequeno);stroke-opacity:.45;stroke-linecap:round;stroke-linejoin:round;}"
        ".gr .ponto-n{fill:var(--c-texto-pequeno);fill-opacity:.55;}"
    )


def _n(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def txt(x, y, s, fs, cls="", anchor="start"):
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{_n(x)}" y="{_n(y)}" font-size="{_n(fs)}"{a}{c}>{esc(str(s))}</text>'


def svg(W, H, partes, rotulo, nome):
    """SVG com 1 unidade = 1 mm; devolve o bloco .gr completo."""
    return (f'<div class="gr gr-{nome}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_n(W)} {_n(H)}" '
            f'width="{_n(W)}mm" height="{_n(H)}mm" role="img" aria-label="{esc(rotulo)}">{"".join(partes)}</svg></div>')


# ---------------------------------------------------------------- registro
def disponiveis():
    """{nome: modulo} dos graficos presentes que cumprem o contrato."""
    out = {}
    for m in pkgutil.iter_modules([str(Path(__file__).parent)]):
        if m.name.startswith("_"):
            continue
        mod = importlib.import_module(f"{__name__}.{m.name}")
        faltam = [a for a in ("NOME", "PERGUNTA", "DADO", "EXEMPLO", "css", "html") if not hasattr(mod, a)]
        if faltam:
            raise ValueError(f"graficos/{m.name}.py nao cumpre o contrato: falta {', '.join(faltam)}")
        if mod.NOME != m.name:
            raise ValueError(f"graficos/{m.name}.py: NOME '{mod.NOME}' deve ser igual ao nome do arquivo")
        out[m.name] = mod
    return dict(sorted(out.items()))


def obter(nome):
    ok = disponiveis()
    if nome not in ok:
        raise ValueError(f"grafico '{nome}' nao existe. Disponiveis: {', '.join(ok) or 'nenhum'}")
    return ok[nome]


_CSS_GALERIA = (
    ".gal h1{margin:0 0 2mm;}"
    ".gal .intro{margin:0 0 var(--mm-vao-entre-blocos);font-size:var(--pt-legenda);line-height:var(--ent-legenda);color:var(--c-texto-pequeno);}"
    ".gal section{break-inside:avoid;margin:0 0 var(--mm-vao-entre-blocos);padding-top:2.2mm;border-top:var(--pt-filete-fino) solid var(--c-fio);}"
    ".gal h2{margin:0;font-size:var(--pt-cartao-titulo);line-height:1.2;color:var(--c-titulo);}"
    ".gal .q{margin:0 0 2.4mm;font-size:var(--pt-legenda);line-height:var(--ent-legenda);color:var(--c-texto-pequeno);}"
    "@media screen and (max-width:700px){body{padding:5mm;}}"
)


def galeria(fmt, nomes=None, titulo="Galeria de gráficos", introducao=None):
    """Pagina HTML de demonstracao: todos os modulos presentes (ou `nomes`) com o EXEMPLO de cada um."""
    mods = disponiveis()
    if nomes:
        mods = {n: obter(n) for n in nomes}
    if not mods:
        raise ValueError("nenhum grafico disponivel para a galeria")
    css = "".join(m.css(fmt) for m in mods.values())
    intro = introducao or "Dados de exemplo fictícios. Uma cor para o dado, neutro no resto, sem caixa."
    corpo = "".join(
        f'<section><h2>{esc(m.NOME.replace("_", " "))}</h2><p class="q">{esc(m.PERGUNTA)} Dado: {esc(m.DADO)}.</p>'
        f'{m.html(m.EXEMPLO, fmt)}</section>' for m in mods.values())
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{esc(titulo)}</title><style>\n{tokens.css(fmt)}\n{css_base(fmt)}{_CSS_GALERIA}\n{css}</style></head>'
            f'<body><main class="gal"><h1>{esc(titulo)}</h1><p class="intro">{esc(intro)}</p>{corpo}</main></body></html>')


def gerar_amostras(pasta, base, nomes=None, titulo="Galeria de gráficos", formatos=("a4", "a5")):
    """Escreve {base}-{fmt}.html, renderiza o PDF e os PNG (pasta/png). Devolve {fmt: resultado do render}."""
    import render
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    out = {}
    for fmt in formatos:
        h = pasta / f"{base}-{fmt}.html"
        h.write_text(galeria(fmt, nomes, titulo), encoding="utf-8")
        out[fmt] = render.renderizar(h, pasta / f"{base}-{fmt}.pdf", fmt, contexto="Gráficos do núcleo", titulo_doc=titulo,
                                     png_dir=pasta / "png")
    return out
