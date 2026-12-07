"""Critica mecanica dos templates de PDF: roda `impeccable detect` no HTML gerado e classifica os achados.

Uso: python critica.py <arquivo.html> [--estrita] [--json]
O detect do Impeccable foi feito para telas. Aqui cada achado e separado em:
  real    = vale para o PDF e vira ajuste no template (ver templates/CRITICA.md)
  ruido   = so existe porque o detect mede tela (pt lido como px, fonte que o design system manda)
Saida: 0 limpo ou so ruido; com --estrita, 3 se houver achado real.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

DETECT = Path.home() / ".claude" / "skills" / "impeccable" / "scripts" / "impeccable"

# regra -> (funcao que diz se e ruido, motivo). Regra fora da tabela e sempre real.
RUIDO = {
    "overused-font": (lambda s: "open sans" in s.lower(),
                      "Open Sans e a fonte unica do design system (L13), nao escolha livre"),
    "oversized-h1": (lambda s: (int((re.match(r"(\d+)px", s) or [0, 0])[1] or 0)) > 1000,
                     "tamanho absurdo: o detect le a manchete em pt como px de tela; o token fixa 21,5 pt"),
}


def _roda(html):
    sh = shutil.which("sh") or shutil.which("bash")
    if not sh or not DETECT.exists():
        return None, "impeccable ausente (detect nao rodou)"
    p = subprocess.run([sh, str(DETECT).replace("\\", "/"), "detect", "--json", str(html)],
                       capture_output=True, text=True, encoding="utf-8")
    txt = p.stdout.strip()
    if p.returncode not in (0, 2) or not txt:
        return None, f"detect falhou (saida {p.returncode}): {(p.stderr or txt)[-200:]}"
    try:
        return json.loads(txt), ""
    except json.JSONDecodeError:
        return None, "detect devolveu saida que nao e JSON"


def critica(html):
    """-> {'ok': bool, 'erro': str, 'achados': [{regra, texto, classe, motivo}], 'reais': n, 'ruido': n}"""
    dados, erro = _roda(html)
    if dados is None:
        return {"ok": False, "erro": erro, "achados": [], "reais": 0, "ruido": 0}
    achados = []
    for d in dados:
        regra, snip = d.get("antipattern", "?"), d.get("snippet", "")
        eh_ruido, motivo = RUIDO.get(regra, (lambda s: False, ""))
        ruido = bool(eh_ruido(snip))
        achados.append({"regra": regra, "texto": snip, "classe": "ruido" if ruido else "real",
                        "motivo": motivo if ruido else (d.get("description", "")[:160])})
    n_ruido = sum(a["classe"] == "ruido" for a in achados)
    return {"ok": True, "erro": "", "achados": achados, "reais": len(achados) - n_ruido, "ruido": n_ruido}


def relatorio(res):
    """Linhas de texto para o log de montar.py e folha.py."""
    if not res["ok"]:
        return [f"critica (impeccable detect): nao rodou, {res['erro']}"]
    if not res["achados"]:
        return ["critica (impeccable detect): limpo"]
    out = [f"critica (impeccable detect): {res['reais']} real, {res['ruido']} ruido de impressao"]
    for a in sorted(res["achados"], key=lambda a: a["classe"] != "real"):
        out.append(f"  [{a['classe']}] {a['regra']}: {a['texto']} | {a['motivo']}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("html")
    ap.add_argument("--estrita", action="store_true", help="achado real derruba o resultado (saida 3)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = critica(a.html)
    print(json.dumps(res, ensure_ascii=False, indent=1) if a.json else "\n".join(relatorio(res)))
    return 3 if a.estrita and res["reais"] else 0


if __name__ == "__main__":
    sys.exit(main())
