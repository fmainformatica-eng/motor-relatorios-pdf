"""Ajudas das pecas do relatorio de oportunidade (corrida_log, mapa_prazos, cartao_oferta, matriz_portas).

O nome comeca com _: a descoberta de graficos ignora este arquivo (ele nao e um grafico, so divide codigo).
Regras que valem para as quatro pecas:
  - HTML e CSS puros, nenhum SVG: texto sempre em HTML (Open Sans, 8,5 pt no corpo, 7,5 pt no miudo);
  - canto reto em tudo, exceto o selo (raio de 0,8 mm); sem listra grossa; so tokens (var(--c-...));
  - a peca nao inventa numero: todo valor mostrado chega como parametro e, com um id de numeros.json, vai dentro de
    <span data-n="id">valor</span>;
  - maiuscula so em rotulo de ate 40 caracteres.
"""
import re

from . import css_base, esc

CORPO_PT = 8.5          # menor corpo de texto do relatorio
MIUDO_PT = 7.5          # menor miudo (eixo, nota, legenda)
RAIO_SELO_MM = 0.8      # unico canto arredondado permitido
NEUTRO = "color-mix(in srgb,var(--c-texto-pequeno) 34%,transparent)"
NEUTRO_FORTE = "color-mix(in srgb,var(--c-texto-pequeno) 62%,transparent)"
_SPAN_N = re.compile(r"&lt;span data-n=&quot;([A-Za-z0-9_.\-]+)&quot;&gt;(.*?)&lt;/span&gt;", re.S)


def valor(v, id_=None):
    """Valor ja formatado pelo chamador; com id de numeros.json vira <span data-n="id">valor</span>."""
    s = esc(str(v))
    return f'<span data-n="{esc(str(id_))}">{s}</span>' if id_ else s


def texto(s):
    """Texto livre escapado; so deixa passar <span data-n="id">..</span> (numero ja resolvido pelo relatorio)."""
    return _SPAN_N.sub(lambda m: f'<span data-n="{m.group(1)}">{m.group(2)}</span>', esc(str(s)))


def rotulo_classe(s):
    """' up' quando o rotulo tem ate 40 caracteres (maiuscula so ai); vazio caso contrario."""
    return " up" if len(str(s)) <= 40 else ""


def opcional_texto(d, chave, onde):
    v = d.get(chave)
    if v is None:
        return None
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{onde}: '{chave}' deve ser texto nao vazio")
    return v.strip()


def css_comum(nome, fmt):
    """CSS que as quatro pecas repetiriam: base do grafico, fonte, tamanhos minimos e o selo."""
    n = f".gr-{nome}"
    return css_base(fmt) + (
        f"{n}{{font-family:'Open Sans';font-size:{CORPO_PT}pt;line-height:1.25;color:var(--c-texto);"
        "font-variant-numeric:lining-nums;font-kerning:normal;font-synthesis:none;"
        "-webkit-print-color-adjust:exact;print-color-adjust:exact;}"
        f"{n} *{{box-sizing:border-box;}}"
        f"{n} .up{{text-transform:uppercase;letter-spacing:.05em;}}"
        f"{n} .miudo{{font-size:{MIUDO_PT}pt;line-height:1.3;color:var(--c-texto-pequeno);}}"
        f"{n} .selo{{display:inline-block;white-space:nowrap;font-size:{MIUDO_PT}pt;line-height:1.2;font-weight:700;"
        f"color:var(--c-titulo);border:.5pt solid var(--c-destaque);border-radius:{RAIO_SELO_MM}mm;padding:.3mm 1.6mm;}}"
        f"{n} .selo.estimativa{{border-style:dashed;}}"
    )
