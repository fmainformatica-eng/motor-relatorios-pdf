"""Gera as 3 galerias de graficos (A4 e A5) em ../../amostras: .html, .pdf e png/. Fonte unica: graficos.galeria(fmt).

Agrupamento (cada grafico aparece em uma galeria so; um modulo novo sem grupo cai na galeria 3):
  1  barras, waffle, colunas e linha (a parte 1 da biblioteca)
  2  numero, prazo, ordem, ligacao e prova (a parte 2)
  3  rosca, kpi marinho e tabela marinha

Uso: python -X utf8 gerar_galerias.py        (python SEM -I: precisa do pymupdf do site do usuario)
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NUCLEO = AQUI.parent
AMOSTRAS = NUCLEO.parent / "amostras"
sys.path.insert(0, str(NUCLEO))
import graficos  # noqa: E402

GALERIAS = {
    1: ("Galeria de gráficos 1", ("barras_ordenadas", "barras_estados", "barra_cheia_vazada", "waffle", "colunas", "linha")),
    2: ("Galeria de gráficos 2", ("faixa_numeros", "regua_prazo", "trilho_estacoes", "cadeia_fios", "matriz_pontos", "numero_prova", "painel_capitulo")),
    3: ("Rosca, KPI e tabela", ("rosca", "kpi_marinho", "tabela_marinha")),
}


def grupos():
    """{n: (titulo, nomes)}; o que existe em graficos/ e nao esta em nenhum grupo entra na galeria 3."""
    existe = set(graficos.disponiveis())
    agrupados = {n for _, nomes in GALERIAS.values() for n in nomes}
    faltando = [n for _, nomes in GALERIAS.values() for n in nomes if n not in existe]
    if faltando:
        raise ValueError("grupo cita grafico que nao existe: " + ", ".join(faltando))
    out = {k: (t, list(n)) for k, (t, n) in GALERIAS.items()}
    out[3][1].extend(sorted(existe - agrupados))
    return out


def gerar(pasta=AMOSTRAS):
    pasta = Path(pasta)
    resultados = {}
    for n, (titulo, nomes) in grupos().items():
        base = f"galeria-graficos-{n}"
        for velho in (pasta / "png").glob(f"{base}-a?-p*.png"):  # PNG de uma geracao anterior com mais folhas
            velho.unlink()
        resultados[n] = graficos.gerar_amostras(pasta, base, nomes, titulo)
    return resultados


def main():
    ok = True
    for n, por_fmt in gerar().items():
        for fmt, r in por_fmt.items():
            print("galeria %d %s: %d pagina(s), ocupacao %s" % (n, fmt, r["paginas"], r["ocupacao"]))
            ok &= r["paginas"] >= 1
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
