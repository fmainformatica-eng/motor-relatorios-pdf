"""Pecas que todo tipo de diagrama da folha reusa (nao e um tipo: o registro ignora este modulo).

marc/legenda/faixa devolvem HTML com o texto ja escapado; ajuste() le o ajuste do formato na config.
"""
import html

e = html.escape

# marcador de tipo: le = anel; propoe = meio cheio; age/grava = cheio (cores de preenchimento e filete, nunca de texto)
_MARC = {
    "lê": '<circle cx="5" cy="5" r="3.6" fill="#fff" stroke="#156082" stroke-width="1.3"/>',
    "propõe": '<circle cx="5" cy="5" r="3.6" fill="#fff" stroke="#153d63" stroke-width="1.3"/><path d="M5 1.4 A3.6 3.6 0 0 1 5 8.6 Z" fill="#153d63"/>',
    "age": '<circle cx="5" cy="5" r="4.2" fill="#153d63"/>',
    "grava": '<circle cx="5" cy="5" r="4.2" fill="#153d63"/>',
}


def marc(tipo):
    if tipo not in _MARC:
        raise ValueError(f"tipo de marcador '{tipo}' desconhecido (use: {', '.join(_MARC)})")
    return f'<svg class="mk" viewBox="0 0 10 10" aria-hidden="true">{_MARC[tipo]}</svg>'


def legenda(pares):
    return "".join(f'<span class="lg">{marc(t)}{e(x)}</span>' for t, x in pares if x)


def faixa(titulo, direita=""):
    """Faixa de secao (h2) com filete marinho; `direita` e HTML (legenda) ou <span>nota</span>."""
    return f'<div class="tt"><h2>{e(titulo)}</h2>{direita}</div>'


def legenda_faixa(titulo, pares):
    return f'<div class="leg"><span class="lead">{e(titulo)}</span>{legenda(pares)}</div>'


def ajuste(cfg, formato):
    return dict((cfg.get("ajuste", {}).get(formato) or {}))
