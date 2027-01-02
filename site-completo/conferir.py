"""Confere uma saída do gerar.py: links, imagens locais, âncoras, etiquetas e endereços do sitemap antigo.
Uso: python conferir.py teste|oficial <pasta> [prefixo]"""
import re, sys, json
from collections import Counter
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit, unquote
modo, R = sys.argv[1], Path(sys.argv[2]); pre = f"/{sys.argv[3]}/" if len(sys.argv) > 3 else "/"
P = {p.relative_to(R).as_posix(): p.read_text(encoding="utf-8") for p in R.rglob("*.html")}
ids = {k: set(re.findall(r'\bid="([^"]+)"', v)) for k, v in P.items()}
arq = {p.relative_to(R).as_posix() for p in R.rglob("*") if p.is_file()}
erros, n = Counter(), 0
def acha(c):
    c = unquote(c)
    if c in ("", "index.html"): return "index.html"
    return c + ".html" if c + ".html" in arq else c if c in arq else None
titulos = Counter()
for k, v in P.items():
    corpo = re.sub(r"<script(?![^>]*ld\+json).*?</script>", "", v, flags=re.S)
    for u in re.findall(r'\s(?:href|src|data-base)="([^"]*)"', corpo):
        u = unescape(u)
        if re.match(r"(https?:|mailto:|tel:|data:)", u): continue
        n += 1; s = urlsplit(u)
        if u.startswith("#"): alvo = k
        elif s.path.startswith(pre): alvo = acha(s.path[len(pre):])
        else: alvo = None
        if not alvo: erros["quebrado " + u] += 1
        elif s.fragment and alvo.endswith(".html") and s.fragment not in ids[alvo] and s.fragment not in ("diagnostico", "conversa"): erros[f"âncora {u}"] += 1
    titulos[re.search(r"<title>(.*?)</title>", v)[1]] += 1
    topo = v[v.index('<nav aria-label="Principal">'):]; topo = topo[:topo.index("</nav>")]
    if any(f'href="{pre}{u}"' not in topo for u in ("sobre", "servicos", "metodologia", "blog")) or "Conversar" not in topo: erros["menu do topo " + k] += 1
    if v.count("<h1") != 1 and k != "index.html": erros["h1 != 1: " + k] += 1
    dup = [i for i, c in Counter(re.findall(r'\sid="([^"]+)"', corpo)).items() if c > 1]
    if dup: erros[f"id repetido {k} {dup[:3]}"] += 1
    if modo == "teste" and ("noindex,nofollow" not in v or "googletagmanager" in v): erros["teste exposto " + k] += 1
    if modo == "oficial" and ("GTM-T8BT32NW" not in v or "event:'whatsapp_click'" not in v or (k == "index.html" and "event:'lead_captured'" not in v) or 'rel="canonical"' not in v or ("noindex" in v and k not in ("404.html", "obrigado.html"))): erros["oficial sem etiqueta " + k] += 1
    for j in re.findall(r'ld\+json">(.*?)</script>', v, re.S): json.loads(j)
antigos = [urlsplit(x).path.strip("/") for x in Path(sys.argv[-1] if sys.argv[-1].endswith(".xml") else "sitemap-antigo.xml").read_text(encoding="utf-8").split("<loc>")[1:] for x in [x.split("</loc>")[0]]]
falta = [a for a in antigos if not acha(a)]
print(modo, len(P), "páginas,", n, "links internos,", sum(erros.values()), "erros;", len(antigos), "endereços antigos, faltando", len(falta), falta[:5])
print("títulos repetidos:", [(t, c) for t, c in titulos.items() if c > 1][:8])
for e, c in erros.most_common(25): print(c, e)
# reprova a publicação: erro de link/etiqueta ou mais de 5 endereços antigos sumidos
if erros or len(falta) > 5: sys.exit("REPROVADO")
