#!/usr/bin/env python
"""Numeros do relatorio: um arquivo numeros.json e a unica fonte de todo numero impresso.

Formato do numeros.json:
  {"numeros": [{"id": "prazo_dias", "valor": 42, "formato": "inteiro|decimal|moeda|percentual|texto",
                "unidade": "dias", "marca": "medido|estimativa", "fonte": "caminho/arquivo.ext:linha"}]}

No texto do relatorio o numero entra como {{n:id}}; resolver() troca por
<span data-n="id">texto formatado</span>. Todo numero tem marca (medido ou estimativa) e fonte
(arquivo:linha, conferida no disco); estimativa sai com " (est.)" junto do numero.
A unidade fica no cadastro (para quem le o json); o texto exibido nao a repete, a frase a escreve.

Uso: python numeros.py numeros.json [conteudo.json]
Saida: uma linha por erro e, no fim, RESULTADO PASSA (exit 0) ou RESULTADO FALHA (exit 1).
Com conteudo.json, confere tambem que todo {{n:id}} do conteudo existe no cadastro.
"""
import html
import json
import re
import sys
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FORMATOS = ("inteiro", "decimal", "moeda", "percentual", "texto")
MARCAS = ("medido", "estimativa")
SUFIXO_ESTIMATIVA = " (est.)"
RE_FONTE = re.compile(r"^(?P<arq>.+):(?P<lin>\d+)$")
RE_MARCADOR = re.compile(r"\{\{n:([A-Za-z0-9_.\-]+)\}\}")


class NumerosErro(Exception):
    """Cadastro ou uso de numero invalido. .erros guarda cada problema em uma linha."""

    def __init__(self, erros):
        self.erros = [erros] if isinstance(erros, str) else list(erros)
        super().__init__("; ".join(self.erros))


@dataclass(frozen=True)
class Numero:
    id: str
    valor: object
    formato: str
    unidade: str
    marca: str
    fonte: str


# ---------------------------------------------------------------- cadastro

def _numerico(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _linhas_do_arquivo(caminho, cache):
    if caminho not in cache:
        cache[caminho] = len(caminho.read_text(encoding="utf-8", errors="replace").splitlines())
    return cache[caminho]


def _confere_fonte(rotulo, fonte, base, cache):
    """Devolve a mensagem de erro da fonte arquivo:linha, ou None se o arquivo abre e tem a linha."""
    m = RE_FONTE.match(fonte)
    if not m:
        return "%s: fonte '%s' fora do formato arquivo:linha" % (rotulo, fonte)
    linha = int(m.group("lin"))
    arq = (Path(base) / m.group("arq"))
    try:
        total = _linhas_do_arquivo(arq, cache)
    except OSError:
        return "%s: arquivo da fonte nao abre (%s)" % (rotulo, m.group("arq"))
    if linha < 1 or linha > total:
        return "%s: linha %d nao existe em %s (%d linha(s))" % (rotulo, linha, m.group("arq"), total)
    return None


def carregar(caminho, base_dir=None, validar_fontes=True):
    """Le o numeros.json e devolve {id: Numero}. Levanta NumerosErro com todos os problemas de uma vez.

    base_dir: pasta de onde as fontes (arquivo:linha) se resolvem; padrao, a pasta do numeros.json.
    validar_fontes=False pula a abertura dos arquivos de fonte (o formato arquivo:linha continua valendo).
    """
    caminho = Path(caminho)
    base = Path(base_dir) if base_dir is not None else caminho.parent
    try:
        bruto = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise NumerosErro("%s nao abre como JSON (%s)" % (caminho.name, e)) from None
    itens = bruto.get("numeros") if isinstance(bruto, dict) else None
    if not isinstance(itens, list):
        raise NumerosErro('%s sem a lista "numeros"' % caminho.name)
    erros, saida, cache, vistos = [], {}, {}, set()
    for pos, item in enumerate(itens, 1):
        if not isinstance(item, dict):
            erros.append("item %d nao e um objeto" % pos)
            continue
        nid = item.get("id")
        if not isinstance(nid, str) or not nid.strip():
            erros.append("item %d sem id" % pos)
            continue
        rotulo = nid
        if nid in vistos:
            erros.append("%s: id repetido" % nid)
            continue
        vistos.add(nid)
        erro_antes = len(erros)
        marca = item.get("marca")
        if not marca:
            erros.append("%s: falta marca (medido ou estimativa)" % rotulo)
        elif marca not in MARCAS:
            erros.append("%s: marca '%s' invalida (use medido ou estimativa)" % (rotulo, marca))
        fonte = item.get("fonte")
        if not fonte or not isinstance(fonte, str):
            erros.append("%s: falta fonte (arquivo:linha)" % rotulo)
        elif validar_fontes:
            e = _confere_fonte(rotulo, fonte, base, cache)
            if e:
                erros.append(e)
        elif not RE_FONTE.match(fonte):
            erros.append("%s: fonte '%s' fora do formato arquivo:linha" % (rotulo, fonte))
        if "valor" not in item or item["valor"] is None:
            erros.append("%s: falta valor" % rotulo)
        formato = item.get("formato")
        if formato is None and "valor" in item:
            formato = "texto" if isinstance(item["valor"], str) else ("inteiro" if isinstance(item["valor"], int) else "decimal")
        if formato not in FORMATOS:
            erros.append("%s: formato '%s' invalido (%s)" % (rotulo, formato, ", ".join(FORMATOS)))
        elif formato != "texto" and "valor" in item and item["valor"] is not None and not _numerico(item["valor"]):
            erros.append("%s: valor nao numerico para o formato %s" % (rotulo, formato))
        if len(erros) == erro_antes:
            saida[nid] = Numero(nid, item["valor"], formato, str(item.get("unidade") or ""), marca, fonte)
    if erros:
        raise NumerosErro(erros)
    return saida


# ---------------------------------------------------------------- formatacao pt-BR

def _ptbr(s):
    """1,234.50 (en) -> 1.234,50 (pt-BR)."""
    return s.replace(",", "\0").replace(".", ",").replace("\0", ".")


def _arredonda(valor, casas):
    return Decimal(str(valor)).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)


def _inteiro(valor):
    return _ptbr("{:,}".format(_arredonda(valor, 0)))


def _decimal(valor, minimo=1):
    """Ate 2 casas, no minimo `minimo`: 3,5 e 12,25 e 3,0."""
    q = _ptbr("{:,.2f}".format(_arredonda(valor, 2)))
    if minimo == 1 and q.endswith("0"):
        q = q[:-1]
    return q


def texto_exibido(n):
    """Numero formatado em pt-BR, com ' (est.)' colado quando a marca e estimativa."""
    v = n.valor
    if n.formato == "inteiro":
        t = _inteiro(v)
    elif n.formato == "decimal":
        t = _decimal(v)
    elif n.formato == "moeda":
        inteiro = Decimal(str(v)) == _arredonda(v, 0)
        t = "R$ " + (_inteiro(v) if inteiro else _ptbr("{:,.2f}".format(_arredonda(v, 2))))
    elif n.formato == "percentual":
        inteiro = Decimal(str(v)) == _arredonda(v, 0)
        t = (_inteiro(v) if inteiro else _decimal(v)) + "%"
    else:
        t = str(v)
    return t + (SUFIXO_ESTIMATIVA if n.marca == "estimativa" else "")


# ---------------------------------------------------------------- uso no conteudo

def resolver(texto, numeros):
    """Troca cada {{n:id}} por <span data-n="id">texto_exibido</span>. Id desconhecido levanta NumerosErro."""
    desconhecidos = sorted({i for i in RE_MARCADOR.findall(texto) if i not in numeros})
    if desconhecidos:
        raise NumerosErro(["id de numero inexistente: %s" % i for i in desconhecidos])

    def troca(m):
        i = m.group(1)
        return '<span data-n="%s">%s</span>' % (i, html.escape(texto_exibido(numeros[i])))
    return RE_MARCADOR.sub(troca, texto)


def resolver_estrutura(obj, numeros):
    """Aplica resolver() em toda string de dicts e listas, recursivamente. Chaves nao mudam."""
    if isinstance(obj, str):
        return resolver(obj, numeros)
    if isinstance(obj, list):
        return [resolver_estrutura(x, numeros) for x in obj]
    if isinstance(obj, dict):
        return {k: resolver_estrutura(v, numeros) for k, v in obj.items()}
    return obj


def ids_usados(obj):
    """Conjunto dos ids citados como {{n:id}} em qualquer string da estrutura."""
    if isinstance(obj, str):
        return set(RE_MARCADOR.findall(obj))
    if isinstance(obj, list):
        return set().union(*(ids_usados(x) for x in obj)) if obj else set()
    if isinstance(obj, dict):
        return set().union(*(ids_usados(v) for v in obj.values())) if obj else set()
    return set()


# ---------------------------------------------------------------- linha de comando

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not 1 <= len(argv) <= 2:
        print("uso: python numeros.py numeros.json [conteudo.json]")
        return 2
    erros = []
    try:
        numeros = carregar(argv[0])
    except NumerosErro as e:
        erros += e.erros
        numeros = None
    if len(argv) == 2:
        try:
            conteudo = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            erros.append("%s nao abre como JSON (%s)" % (Path(argv[1]).name, e))
            conteudo = None
        if conteudo is not None and numeros is not None:
            for i in sorted(ids_usados(conteudo) - set(numeros)):
                erros.append("conteudo cita {{n:%s}} que nao esta no numeros.json" % i)
            for i in sorted(set(numeros) - ids_usados(conteudo)):
                print("AVISO %s: cadastrado e nao usado no conteudo" % i)
    for e in erros:
        print("ERRO %s" % e)
    if not erros:
        print("OK   %d numero(s) com marca e fonte conferidas" % len(numeros))
    print("RESULTADO FALHA" if erros else "RESULTADO PASSA")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
