"""Ficha 2 do MAPA-figuras: waffle, um quadrado por unidade, 2 a 3 classes (v11 f.5, f.10)."""
import math

from . import Tela, css_base, exigir_itens, exigir_numero, exigir_texto, num, svg, tw, txt

NOME = "waffle"
PERGUNTA = "Que parte do todo?"
DADO = "contagem inteira em 2 a 3 classes"
EXEMPLO = {
    "classes": [
        {"rotulo": "resolvidos sem o time", "n": 127, "destaque": True},
        {"rotulo": "com apoio do time", "n": 50},
        {"rotulo": "escalados", "n": 12},
    ],
    "unidade": "chamados",
}


def css(fmt):
    return css_base(fmt)


def html(dados, fmt, largura_mm=None, colunas=None, **opts):
    T = Tela(fmt, largura_mm)
    cl = exigir_itens(dados, "classes", NOME, 2, 3)
    classes = []
    for i, c in enumerate(cl):
        if not isinstance(c, dict):
            raise ValueError(f"{NOME}: classe {i + 1} deve ser um dict com rotulo e n")
        r = exigir_texto(c.get("rotulo"), f"{NOME} classe {i + 1}")
        n = exigir_numero(c.get("n"), f"{NOME} '{r}'")
        if not float(n).is_integer():
            raise ValueError(f"{NOME}: '{r}' tem n={n}; waffle conta unidades inteiras")
        classes.append((r, int(n), bool(c.get("destaque"))))
    total = sum(n for _, n, _ in classes)
    if total <= 0:
        raise ValueError(f"{NOME}: total zero")
    if total > 400:
        raise ValueError(f"{NOME}: {total} unidades; acima de 400 o quadrado nao se le (use barras)")
    unidade = dados.get("unidade", "")
    fs, dest = T.rot, T.dest
    rot_w = max(max(tw(r, fs, 700), tw(num(n), dest, 700) + 1.8 + tw("100%", fs)) for r, n, _ in classes) + 2
    gw = T.W - rot_w - 6                           # largura da grade
    cols = colunas or max(5, round(math.sqrt(total * 2.0)))
    if not isinstance(cols, int) or cols < 1:
        raise ValueError(f"{NOME}: 'colunas' deve ser inteiro positivo")
    celula = min(gw / cols, 3.9)
    q = celula * 0.8
    linhas = math.ceil(total / cols)
    gw = celula * cols
    if not any(d for _, _, d in classes):  # sem destaque marcado: a primeira classe leva a cor do dado
        classes[0] = (classes[0][0], classes[0][1], True)
    tons, marca = iter(("neutro", "neutro2")), []
    for r, n, d in classes:
        marca += [("dado" if d else next(tons))] * n
    p = []
    for k, cls in enumerate(marca):
        p.append(f'<rect x="{(k % cols) * celula:.2f}" y="{(k // cols) * celula:.2f}" width="{q:.2f}" height="{q:.2f}" class="{cls}"/>')
    H = max(linhas * celula, 3 * fs * 3.1)
    # rotulos diretos a direita, cada um na altura do bloco da sua classe; empurra para baixo se colidir
    x_r = gw + 6
    ini, ys = 0, []
    for r, n, d in classes:
        a, b = ini // cols, (ini + n - 1) // cols
        ys.append(((a + b + 1) / 2) * celula)
        ini += n
    bloco = dest + fs * 1.5
    for j in range(len(ys)):
        ys[j] = max(ys[j] - bloco / 2, (ys[j - 1] + bloco + 1.2) if j else 0)
    if ys[-1] + bloco > H:
        H = ys[-1] + bloco
    for (r, n, d), y in zip(classes, ys):
        p.append(txt(x_r, y + dest * 0.8, num(n), dest, "td" if d else "tv"))
        p.append(txt(x_r + tw(num(n), dest, 700) + 1.8, y + dest * 0.8, f"{round(100 * n / total)}%", fs))
        p.append(txt(x_r, y + dest * 0.8 + fs * 1.3, r, fs, "td" if d else ""))
    return svg(T.W, H, p, f"Waffle de {total} {unidade}: " + "; ".join(f"{r} {n}" for r, n, _ in classes), NOME)
