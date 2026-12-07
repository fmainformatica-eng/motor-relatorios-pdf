#!/usr/bin/env bash
# Uso: checar-celular.sh <arquivo.html> [largura=375]
# Abre a pagina num iframe da largura pedida (o Edge sem janela nao desce de ~480 px) e lista:
# rolagem lateral, elemento que sai da tela, celula de tabela cortada e altura dos valores do resumo.
# Saida esperada: scrollW igual a W e nenhuma linha SAI ou CORTA.
# O resultado sai por PDF, nao por --dump-dom: no Windows o msedge.exe volta antes de o processo
# headless terminar e o stdout dele se perde (conferido em 20/11/2026). Por isso espera o arquivo.
set -e
W=${2:-375}; T=$(mktemp -d); cp "$1" "$T/chk.html"
cat >> "$T/chk.html" <<'JS'
<script>
addEventListener('load',()=>setTimeout(()=>{const W=document.documentElement.clientWidth,r=[];
r.push('scrollW='+document.documentElement.scrollWidth+' W='+W);
document.querySelectorAll('.folha *').forEach(e=>{if(e.closest('figure'))return;const b=e.getBoundingClientRect();if(b.width&&b.right>W+1)r.push('SAI '+e.tagName+'.'+e.className+' '+Math.round(b.right)+' '+(e.textContent||'').trim().slice(0,30))});
document.querySelectorAll('th,td').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)r.push('CORTA '+e.textContent.trim().slice(0,30))});
document.querySelectorAll('.kpis .valor').forEach(e=>r.push('resumo h='+Math.round(e.getBoundingClientRect().height)+' '+e.textContent));
const o=document.createElement('pre');o.id='res';o.textContent=r.join('\n');document.body.appendChild(o)},1500));
</script>
JS
cat > "$T/wrap.html" <<HTML
<style>@page{size:A4;margin:10mm}pre{font:9pt monospace;white-space:pre-wrap;word-break:break-all}</style>
<iframe id=f src=chk.html style='width:${W}px;height:800px;border:0'></iframe>
<script>setTimeout(()=>{let t;try{const x=document.getElementById('f').contentDocument.getElementById('res');t=x?x.textContent:'sem resultado'}catch(e){t='erro '+e}
document.body.innerHTML='';const o=document.createElement('pre');o.textContent='@@\n'+t+'\n@@';document.body.appendChild(o)},5000)</script>
HTML
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
[ -x "$E" ] || E="/c/Program Files/Microsoft/Edge/Application/msedge.exe"
OUT="$T/res.pdf"
"$E" --headless=new --disable-gpu --no-pdf-header-footer --allow-file-access-from-files --virtual-time-budget=10000 \
  --print-to-pdf="$(cygpath -w "$OUT")" "file:///$(cygpath -m "$T/wrap.html")" >/dev/null 2>&1 || true
# espera o PDF aparecer e parar de crescer (ate 90 s)
a=-1; for i in $(seq 1 90); do
  if [ -s "$OUT" ]; then b=$(wc -c < "$OUT"); [ "$b" = "$a" ] && break; a=$b; fi; sleep 1
done
[ -s "$OUT" ] || { echo "sem resultado: o Edge nao gerou o PDF em 90 s"; exit 1; }
python - "$OUT" <<'PY'
import sys, pymupdf
t = "".join(p.get_text() for p in pymupdf.open(sys.argv[1]))
t = t.split("@@", 2)[1] if t.count("@@") >= 2 else t
print("\n".join(l for l in t.strip().splitlines() if l.strip()).encode("ascii", "replace").decode())
PY
rm -rf "$T" 2>/dev/null || true
