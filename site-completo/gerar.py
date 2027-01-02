"""Gera o site completo da ProjetIQ (página nova, blog inteiro e páginas institucionais).
Uso: python gerar.py teste|oficial <pasta-de-saida> [prefixo]
  teste:   escondido do Google, sem medição, dentro de um prefixo (ex.: projetiq-site)
  oficial: para www.projetiq.com.br, com endereço canônico, sitemap e Tag Manager
Não altera ../blog: roda uma cópia do montar.py e aproveita o resultado."""
import html, json, math, re, shutil, subprocess, sys, tempfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup, Comment

AQUI = Path(__file__).parent
MODO, SAIDA = sys.argv[1], Path(sys.argv[2])
PREFIXO = f"/{sys.argv[3].strip(chr(47))}/" if len(sys.argv) > 3 else "/"
assert MODO in ("teste", "oficial")
SITE = "https://www.projetiq.com.br"
E = lambda s: html.escape(s, quote=True)
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
POR_PAGINA = 10
INSTITUCIONAIS = ["sobre", "servicos", "metodologia", "contato", "termos-de-uso", "politica-de-privacidade",
                  "diagnostico-operacional-hotel", "diagnostico-operacional-restaurante", "obrigado"]

# ---------- aproveita o blog novo (../blog) ----------
tmp = Path(tempfile.mkdtemp())
shutil.copytree(AQUI.parent / "blog", tmp / "blog", ignore=shutil.ignore_patterns("saida", "clientes", "__pycache__"))
subprocess.run([sys.executable, str(tmp / "blog" / "montar.py")], check=True)
NOVO = tmp / "blog" / "saida"
assert not SAIDA.exists() or not any(SAIDA.iterdir()), f"{SAIDA} precisa estar vazia"
SAIDA.mkdir(parents=True, exist_ok=True)
shutil.copytree(NOVO / "oficial", SAIDA, dirs_exist_ok=True)
(SAIDA / "sitemap-novos-artigos.xml").unlink()
shutil.copytree(AQUI / "publico", SAIDA, dirs_exist_ok=True)
modelo = (SAIDA / "blog" / "dores-do-dono.html").read_text(encoding="utf-8")
logo = (AQUI.parent / "blog" / "base" / "logo.svg").read_text(encoding="utf-8").strip()
slugs_novos = {p.stem for p in (SAIDA / "blog").glob("*.html")}

simb = re.sub(r"^<svg[^>]*>|</svg>$", "", logo).replace('class="simbolo"', 'style="fill:var(--simbolo,#B25817)"')
(SAIDA / "blog-dores" / "logo.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 246"><symbol id="l" viewBox="0 0 1000 246">{simb}</symbol><use href="#l"/></svg>', encoding="utf-8")
LOGO = '<svg class="logo" viewBox="0 0 1000 246" aria-hidden="true"><use href="/blog-dores/logo.svg#l"/></svg>'
with open(SAIDA / "blog-dores" / "estilo.css", "a", encoding="utf-8") as f:
    f.write("\n" + (AQUI / "extra.css").read_text(encoding="utf-8"))
shutil.copy(AQUI / "acervo.js", SAIDA / "blog-dores" / "acervo.js")

cabecalho = modelo[modelo.index('<a class="pular"'):modelo.index("</header>") + 9].replace(' aria-current="page"', "")
rodape = modelo[modelo.index("<footer"):modelo.index("</footer>") + 9]
RODAPE_LINKS = "".join(f'<li><a href="/{u}">{n}</a></li>\n    ' for u, n in [("sobre", "Sobre"), ("servicos", "Serviços"), ("metodologia", "Metodologia"), ("blog", "Blog"), ("contato", "Contato")])

def rodape_completo(t):
    """Páginas institucionais no rodapé, privacidade no próprio site e termos."""
    i, j = t.index("<footer"), t.index("</footer>")
    r = t[i:j]
    assert r.count("<ul>") == 1
    r = r.replace("<ul>", "<ul>\n    " + RODAPE_LINKS, 1)
    r, n = re.subn(r'<li><a href="[^"]*politica-de-privacidade"[^>]*>Privacidade</a></li>', '<li><a href="/politica-de-privacidade">Privacidade</a></li>\n    <li><a href="/termos-de-uso">Termos de uso</a></li>', r)
    assert n == 1
    return t[:i] + r + t[j:]

ORG = {"@type": "Organization", "@id": SITE + "/#organization", "name": "ProjetIQ", "url": SITE, "logo": {"@type": "ImageObject", "url": SITE + "/projetiq-logo-horizontal.png"},
       "telephone": "+55 11 5192-8178", "email": "contato.projetiq@gmail.com", "sameAs": ["https://www.linkedin.com/company/projetiq/", "https://www.instagram.com/projetiq/"]}
FONTE = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Reenie+Beanie&display=swap"'
ICONES = '<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">\n<link rel="apple-touch-icon" href="/apple-icon.png">'

def pagina(caminho, titulo, desc, miolo, ld, tipo="website", imagem=None, extra="", js="", indexar=True):
    url = SITE + ("/" + caminho if caminho else "/")
    img = imagem or {"url": SITE + "/blog-dores/img/blog.png", "w": 1200, "h": 630}
    tam = f'\n<meta property="og:image:width" content="{img["w"]}">\n<meta property="og:image:height" content="{img["h"]}">' if img.get("w") else ""
    robos = "index,follow,max-image-preview:large" if indexar else "noindex,follow"
    t = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robos}">
<meta property="og:type" content="{tipo}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="ProjetIQ">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{E(img['url'])}">{tam}
<meta name="twitter:card" content="summary_large_image">{extra}
<meta name="theme-color" content="#F4EFE6">
<link rel="preconnect" href="https://fonts.googleapis.com">
{FONTE} media="print" onload="this.media='all'">
<noscript>{FONTE}></noscript>
<link rel="stylesheet" href="/blog-dores/estilo.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>
</head>
<body>
{cabecalho}
<main id="conteudo">
{miolo}
</main>
{rodape}
<script src="/blog-dores/blog.js"></script>{js}
</body>
</html>
"""
    destino = SAIDA / ((caminho or "index") + ".html")
    destino.parent.mkdir(parents=True, exist_ok=True)
    assert not destino.exists(), destino
    destino.write_text(t, encoding="utf-8")

def migalhas(*itens):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate((("Início", "/"),) + itens)]}

fio = lambda forma, modo: f'<svg class="fio" data-forma="{forma}" data-modo="{modo}" aria-hidden="true"><path/><path/></svg>'
ZAP = "https://wa.me/551151928178?text="
def convite(pergunta, texto="São nove perguntas sobre o dia a dia da empresa. No fim, você vê qual nó está mais apertado e por onde começar.",
            botao='<a class="botao" href="/#diagnostico">Descobrir onde está o meu nó</a>', msg="Oi!%20Vi%20o%20site%20da%20ProjetIQ%20e%20quero%20conversar%20sobre%20a%20minha%20opera%C3%A7%C3%A3o."):
    return f"""<section class="bFim cor faixa"><div class="dentro">
  <h2>{pergunta}</h2>
  <div><p>{texto}</p>
  <div class="acoes">{botao}<a class="elo" href="{ZAP}{msg}" target="_blank" rel="noopener">Conversar no WhatsApp</a></div></div>
</div></section>"""

# ---------- artigos do WordPress ----------
D = json.loads((AQUI / "dados" / "artigos.json").read_text(encoding="utf-8"))
ARTS, MIDIAS, CATS = D["artigos"], D["midias"], {int(k): v for k, v in D["categorias"].items()}
ARTS.sort(key=lambda a: a["date_gmt"], reverse=True)
SLUGS = {a["slug"] for a in ARTS} | slugs_novos
assert not {a["slug"] for a in ARTS} & slugs_novos, "endereço repetido entre o acervo e o blog novo"
texto_puro = lambda h: re.sub(r"\s+", " ", BeautifulSoup(h, "html.parser").get_text(" ", strip=True)).strip()
PERMITIDAS = {"p", "h2", "h3", "h4", "ul", "ol", "li", "strong", "em", "b", "i", "a", "br", "blockquote", "figure", "figcaption", "img", "table", "thead", "tbody", "tfoot", "tr", "td", "th", "hr", "code", "pre", "sup", "sub"}
MANTER = {"a": {"href", "target", "rel"}, "img": {"src", "srcset", "sizes", "alt", "width", "height", "loading", "decoding"}, "td": {"colspan", "rowspan"}, "th": {"colspan", "rowspan", "scope"}, "ol": {"start"}, "h2": {"id"}, "h3": {"id"}, "div": {"class"}}
soltos = Counter()

def destino_interno(u):
    """Endereço novo de um link interno; None se é externo; '' se a página não existe."""
    s = urlsplit(u)
    if s.scheme in ("mailto", "tel") or (s.netloc and "projetiq.com.br" not in s.netloc) or u.startswith("#"): return None
    if s.path.startswith("/wp-content/"): return None
    p = s.path.strip("/"); fim = p.split("/")[-1]
    if fim in SLUGS: return "/blog/" + fim
    if p in INSTITUCIONAIS + ["blog", ""]: return "/" + p
    return ""

def ident(texto, usados):
    import unicodedata
    b = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", texto.lower()).encode("ascii", "ignore").decode()).strip("-") or "parte"
    i, n = b, 2
    while i in usados: i, n = f"{b}-{n}", n + 1
    usados.add(i)
    return i

def limpar(conteudo):
    s = BeautifulSoup(conteudo, "html.parser")
    for c in s.find_all(string=lambda x: isinstance(x, Comment)): c.extract()
    for t in s.find_all(["script", "style", "noscript", "iframe", "form", "object", "embed"]): t.decompose()
    for t in s.find_all("h1"): t.name = "h2"
    for t in s.find_all(True):
        if t.name not in PERMITIDAS: t.unwrap(); continue
        if t.name == "img":
            src = t.get("data-src") or t.get("src", "")
            if not src.startswith("http"): t.decompose(); continue
            t["src"] = src
            conj = t.get("data-srcset") or t.get("srcset")
            if conj: t["srcset"] = conj; t["sizes"] = "(max-width:820px) 92vw, 640px"
            t["loading"] = "lazy"; t["decoding"] = "async"; t["alt"] = t.get("alt", "")
        if t.name == "a":
            u = t.get("href", "").strip(); d = destino_interno(u)
            if not u or d == "": soltos[u] += 1; t.unwrap(); continue
            if d is not None: t.attrs = {"href": d}
            elif not u.startswith("#"): t["target"] = "_blank"; t["rel"] = "noopener"
        t.attrs = {k: v for k, v in t.attrs.items() if k in MANTER.get(t.name, ())}
    usados, toc = {"conteudo", "texto"}, []
    for h in s.find_all(["h2", "h3"]):
        tx = h.get_text(" ", strip=True)
        if not tx: h.decompose(); continue
        h["id"] = ident(tx, usados)
        if h.name == "h2": toc.append((h["id"], tx))
    for tb in s.find_all("table"): tb.wrap(s.new_tag("div", attrs={"class": "tab"}))
    for p in s.find_all("p"):
        if not p.get_text(strip=True) and not p.find("img"): p.decompose()
    return str(s), toc

for a in ARTS:
    a["titulo"] = texto_puro(a["title"]["rendered"]); a["desc"] = texto_puro(a["excerpt"]["rendered"]).replace("[…]", "…")
    a["html"], a["toc"] = limpar(a["content"]["rendered"])
    a["palavras"] = len(texto_puro(a["html"]).split()); a["min"] = max(1, round(a["palavras"] / 200))
    if not a["desc"]: a["desc"] = texto_puro(a["html"])[:155].rsplit(" ", 1)[0] + "…"
    a["cats"] = [c for c in a["categories"] if CATS.get(c) not in ("Blog", "Uncategorized", None)]

# artigos parecidos: palavras do título em comum, dando mais peso às raras
COMUNS = set("como para sem que uma por com dos das nao não sua seu mais quando the o a e de do da em no na os as um ao ou é".split())
for a in ARTS: a["tk"] = {w for w in re.findall(r"\w{3,}", a["titulo"].lower()) if w not in COMUNS}
df = Counter(w for a in ARTS for w in a["tk"]); onde = defaultdict(list)
for i, a in enumerate(ARTS):
    for w in a["tk"]: onde[w].append(i)
def parecidos(i):
    n = Counter()
    for w in ARTS[i]["tk"]:
        for j in onde[w]: n[j] += math.log(len(ARTS) / df[w])
    n.pop(i, None)
    r = [j for j, _ in sorted(n.items(), key=lambda x: (-x[1], x[0]))[:4]]
    return [ARTS[j] for j in (r + [j for j in range(len(ARTS)) if j != i and j not in r])[:4]]

FORMAS = {"Liderança e Gestão": "fila", "Gestão de Projetos": "prazo", "Processos e Estrutura": "bastao", "Diagnóstico Operacional": "logo", "Ferramentas e Tecnologia": "bastao", "Organização e Crescimento": "equipe"}
def item(a): return f'<li><h3><a href="/blog/{a["slug"]}">{E(a["titulo"])}</a></h3><p>{E(a["desc"])}</p><small>{a["min"]} min de leitura</small></li>'
def data_br(iso): d = datetime.fromisoformat(iso); return f"{d.day} de {MESES[d.month - 1]} de {d.year}"

for i, a in enumerate(ARTS):
    m = MIDIAS.get(str(a["featured_media"])); url = f'{SITE}/blog/{a["slug"]}'
    pub, mod = a["date_gmt"], max(a["modified_gmt"], a["date_gmt"])
    forma = next((FORMAS[CATS[c]] for c in a["cats"] if CATS[c] in FORMAS), list(FORMAS.values())[a["id"] % 6])
    capa = ""
    if m:
        wh = f' width="{m["w"]}" height="{m["h"]}"' if m["w"] else ""
        capa = f'<figure class="capa"><img src="{E(m["url"])}" alt="{E(m["alt"])}"{wh} decoding="async" fetchpriority="high"></figure>'
    ld = [ORG, {"@type": "BlogPosting", "@id": url + "#artigo", "mainEntityOfPage": url, "headline": a["titulo"], "description": a["desc"], "datePublished": pub + "Z", "dateModified": mod + "Z", "inLanguage": "pt-BR",
                "wordCount": a["palavras"], "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]}, **({"image": m["url"]} if m else {}), **({"articleSection": CATS[a["cats"][0]]} if a["cats"] else {})},
          migalhas(("Blog", "/blog"), (a["titulo"], "/blog/" + a["slug"]))]
    toc = f'<nav aria-label="Neste artigo"><strong>Neste artigo</strong><ul>{"".join(f"""<li><a href="#{x}">{E(t)}</a></li>""" for x, t in a["toc"])}</ul></nav>' if a["toc"] else ""
    miolo = f"""<article class="artigo faixa"><div class="dentro">
<nav class="trilha" aria-label="Você está em"><ol><li><a href="/">Início</a></li><li><a href="/blog">Blog</a></li></ol></nav>
<header class="aTopo"><h1>{E(a['titulo'])}</h1><p class="bMeta">Equipe ProjetIQ, <time datetime="{mod[:10]}">{data_br(mod)}</time>. {a['min']} min de leitura.</p></header>
<div class="aCorpo">
<aside class="aLado"><div>{fio(forma, 'leitura')}{toc}</div></aside>
<div class="texto" id="texto">
{capa}
{a['html']}
</div></div></div></article>
<section class="aLeia faixa"><div class="dentro"><h2>Continue por aqui</h2><ul class="bLista">{''.join(map(item, parecidos(i)))}</ul></div></section>
{convite('Onde está o nó da sua operação?')}"""
    ex = f'\n<meta property="article:published_time" content="{pub}Z">\n<meta property="article:modified_time" content="{mod}Z">'
    pagina("blog/" + a["slug"], a["titulo"] + (" | ProjetIQ" if len(a["titulo"]) <= 60 else ""), a["desc"], miolo, ld, "article", m, ex)

# ---------- lista do blog ----------
usadas = [c for c in CATS if any(c in a["cats"] for a in ARTS)]
(SAIDA / "blog" / "indice.json").write_text(json.dumps([[a["slug"], a["titulo"], a["cats"]] for a in ARTS], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
total = -(-len(ARTS) // POR_PAGINA); end = lambda n: "/blog" if n == 1 else f"/blog/page/{n}"
for n in range(1, total + 1):
    lote = ARTS[(n - 1) * POR_PAGINA:n * POR_PAGINA]; nums = sorted({1, total, *range(max(1, n - 2), min(total, n + 2) + 1)}); pg = []
    if n > 1: pg.append(f'<a href="{end(n - 1)}" rel="prev">Anterior</a>')
    for k, x in enumerate(nums):
        if k and x - nums[k - 1] > 1: pg.append("<span>…</span>")
        pg.append(f'<a href="{end(x)}"' + (' aria-current="page"' if x == n else "") + f' aria-label="Página {x}">{x}</a>')
    if n < total: pg.append(f'<a href="{end(n + 1)}" rel="next">Próxima</a>')
    abre = f"""<section class="bAbre faixa"><div class="dentro"><div><h1>{'Gestão de projetos e organização operacional, sem improviso.' if n == 1 else f'Todos os artigos, página {n}'}</h1><p>Artigos diretos sobre processos, projetos e operação, para quem quer clareza e menos caos no dia a dia.</p></div>{fio('logo', 'abre')}</div></section>"""
    destaque = """<section class="bComece escuro faixa"><div class="dentro"><span class="mao">O que o dono pensa e não fala.</span><div><h2>Para dono de agência, software house ou SaaS</h2><p>Férias que não acontecem, prazo no escuro, promessa que ninguém avisou: comece por aqui.</p><a class="botao" href="/blog/dores-do-dono">Ver a série</a></div></div></section>""" if n == 1 else ""
    busca = f"""<form class="busca" id="busca" data-base="/" role="search"><div><label for="q">Buscar no blog</label><input id="q" name="q" type="search" autocomplete="off"></div><div><label for="cat">Assunto</label><select id="cat" name="cat"><option value="">Todos</option>{''.join(f'<option value="{c}">{E(CATS[c])}</option>' for c in usadas)}</select></div></form><p id="conta" role="status"></p>"""
    miolo = f"""{abre}{destaque}
<section class="acervo faixa" aria-label="Artigos"><div class="dentro">{busca}<ul class="bLista" id="lista">{''.join(map(item, lote))}</ul><nav class="paginas" aria-label="Páginas do blog">{''.join(pg)}</nav></div></section>
{convite('Onde está o nó da sua operação?')}"""
    ld = [ORG, {"@type": "CollectionPage", "@id": SITE + end(n) + "#pagina", "url": SITE + end(n), "name": "Blog da ProjetIQ", "inLanguage": "pt-BR", "publisher": {"@id": ORG["@id"]}}, migalhas(("Blog", "/blog"))]
    pagina(end(n)[1:], "Blog ProjetIQ: gestão de projetos e processos para PMEs" + (f" (página {n})" if n > 1 else ""),
           "Artigos sobre processos, projetos e operação para gestores que querem clareza, previsibilidade e menos caos no dia a dia." + (f" Página {n} de {total}." if n > 1 else ""), miolo, ld, js='\n<script src="/blog-dores/acervo.js"></script>')

# ---------- páginas institucionais: mesmo texto do site atual, no desenho novo ----------
GRUPOS = {"Pilar": "Pilares", "Frente principal": "Frentes principais", "Como a atuacao acontece": "Como a atuação acontece"}
def dentro(e):
    c = BeautifulSoup(str(e), "html.parser").find()
    for t in c.find_all(True):
        if t.name == "a":
            u = t.get("href", ""); d = destino_interno(u)
            if d == "": t.unwrap()
            else: t.attrs = {"href": d if d is not None else u}
        elif t.name in ("strong", "em", "br"): t.attrs = {}
        else: t.unwrap()
    return re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s+", " ", c.decode_contents()).strip()).replace("`n", "")

def institucional(nome):
    s = BeautifulSoup((AQUI / "paginas" / f"{nome}.html").read_text(encoding="utf-8"), "html.parser")
    titulo = s.title.get_text(strip=True); desc = s.find("meta", attrs={"name": "description"})["content"]
    for t in s.select("script,style,svg,noscript,header,nav,footer,#side-bar,form,button"): t.decompose()
    legal = nome in ("termos-de-uso", "politica-de-privacidade", "obrigado")
    com_titulo = bool(s.select("h2.title")); usados, toc, out = {"conteudo", "texto"}, [], []; h1 = ""; grupo = None; pend = None; lista = []; visto_h2 = False
    def fecha():
        if lista: out.append("<ul>" + "".join(f"<li>{x}</li>" for x in lista) + "</ul>"); lista.clear()
    def cab(nivel, tx):
        fecha(); i = ident(tx, usados)
        if nivel == 2: toc.append((i, tx))
        out.append(f'<h{nivel} id="{i}">{E(tx)}</h{nivel}>')
    for e in s.body.find_all(["h1", "h2", "h3", "p", "li", "span"]):
        if e.find_parent(["p", "li", "h1", "h2", "h3", "a", "button"]): continue
        cl = " ".join(e.get("class", [])); tx = re.sub(r"\s+", " ", e.get_text(" ", strip=True))
        if not tx: continue
        if "cta-disc" in cl or ("pre-title" in cl and tx == "Contato"): break
        if e.name == "h1": h1 = tx; continue
        if not h1: continue
        if "pre-title" in cl or "eyebrow" in cl: continue
        if "kicker" in cl or "step-number" in cl:
            fecha(); pend = None if re.fullmatch(r"[\d ]+", tx) else tx; continue
        if e.name in ("h2", "h3"):
            if pend in GRUPOS:
                if grupo != pend: cab(2, GRUPOS[pend])
                grupo = pend; cab(3, tx)
            else:
                grupo = None; cab(2 if (not com_titulo or "title" in cl or not visto_h2) else 3, tx)
            visto_h2 = True; pend = None; continue
        if pend: cab(3, pend); pend = None
        if e.name in ("li", "span"): lista.append(dentro(e)); continue
        fecha(); out.append(f'<p>{"<strong>Entrega:</strong> " if "deliverable" in cl else ""}{dentro(e)}</p>')
    fecha(); assert h1 and out, nome
    lado = f'<aside class="aLado"><div>{fio("logo", "leitura")}<nav aria-label="Nesta página"><strong>Nesta página</strong><ul>{"".join(f"""<li><a href="#{x}">{E(t)}</a></li>""" for x, t in toc)}</ul></nav></div></aside>' if len(toc) > 1 else ""
    fim = "" if legal else convite("Solicite o diagnóstico da sua operação.", "A conversa é gratuita e sem compromisso. Conte o que está travando e a gente responde em até 1 dia útil.", '<a class="botao" href="/contato">Ver canais de contato</a>', "Oi!%20Vi%20o%20site%20da%20ProjetIQ%20e%20quero%20um%20diagn%C3%B3stico%20operacional.") if nome.startswith("diagnostico") else convite("Qual nó prende a sua operação?")
    if nome == "obrigado": out.append(f'<p><a class="botao" href="{ZAP}Oi!%20Acabei%20de%20enviar%20um%20briefing%20pelo%20site." target="_blank" rel="noopener">Continuar pelo WhatsApp</a></p>')
    miolo = f"""<article class="artigo faixa"><div class="dentro">
<nav class="trilha" aria-label="Você está em"><ol><li><a href="/">Início</a></li></ol></nav>
<header class="aTopo"><h1>{E(h1)}</h1></header>
<div class="aCorpo">{lado}<div class="texto" id="texto">{''.join(out)}</div></div></div></article>{fim}"""
    pagina(nome, titulo.replace("Projetiq", "ProjetIQ"), desc, miolo, [ORG, {"@type": "WebPage", "@id": f"{SITE}/{nome}#pagina", "url": f"{SITE}/{nome}", "name": titulo, "inLanguage": "pt-BR", "publisher": {"@id": ORG["@id"]}}, migalhas((h1, "/" + nome))], indexar=nome != "obrigado")

for n in INSTITUCIONAIS:
    if n != "contato": institucional(n)
pagina("contato", "Fale com a ProjetIQ: diagnóstico gratuito para sua empresa", "Fale com a ProjetIQ pelo WhatsApp, telefone ou e-mail. A conversa é gratuita e sem compromisso, com retorno inicial em até 1 dia útil.", f"""<article class="artigo faixa"><div class="dentro">
<nav class="trilha" aria-label="Você está em"><ol><li><a href="/">Início</a></li></ol></nav>
<header class="aTopo"><h1>Comece a conversa com contexto sobre a sua operação.</h1></header>
<div class="aCorpo"><div class="texto" id="texto">
<p>Para gestores e donos de empresa que cresceram em demanda, mas perderam o controle da operação. A conversa é gratuita e sem compromisso.</p>
<h2 id="whatsapp">WhatsApp</h2><p>Canal mais rápido para iniciar a conversa. Conte o nome da empresa, o que está travando e o que já foi tentado.</p>
<p><a class="botao" href="{ZAP}Oi!%20Quero%20conversar%20com%20a%20ProjetIQ%20sobre%20a%20minha%20opera%C3%A7%C3%A3o." target="_blank" rel="noopener">Chamar no WhatsApp</a></p>
<h2 id="email">E-mail</h2><p>Ideal para enviar contexto e materiais: <a href="mailto:contato.projetiq@gmail.com">contato.projetiq@gmail.com</a></p>
<h2 id="telefone">Telefone</h2><p><a href="tel:+551151928178">+55 11 5192-8178</a></p>
<h2 id="primeiro-contato">Como funciona o primeiro contato</h2><p>Conversa diagnóstica e próximo passo claro, com retorno inicial em até 1 dia útil. Veja a <a href="/metodologia">metodologia</a>.</p>
</div></div></div></article>{convite('Ainda não sabe por onde começar?')}""", [ORG, {"@type": "ContactPage", "@id": SITE + "/contato#pagina", "url": SITE + "/contato", "name": "Contato", "inLanguage": "pt-BR", "publisher": {"@id": ORG["@id"]}}, migalhas(("Contato", "/contato"))])
pagina("404", "Página não encontrada | ProjetIQ", "Esta página não existe ou mudou de endereço.", """<article class="artigo faixa"><div class="dentro"><header class="aTopo"><h1>Esse fio não leva a lugar nenhum.</h1></header><div class="aCorpo"><div class="texto" id="texto"><p>A página não existe ou mudou de endereço.</p><p><a class="botao" href="/blog">Buscar no blog</a></p><p><a href="/">Voltar para o início</a></p></div></div></div></article>""", [ORG], indexar=False)

# ---------- página inicial ----------
casa = (NOVO / "avaliacao" / "index.html").read_text(encoding="utf-8")
casa = re.sub(r'href="\./blog/([\w-]+)\.html"', r'href="/blog/\1"', casa).replace('href="./blog.html"', 'href="/blog"')
tit = html.unescape(re.search(r"<title>(.*?)</title>", casa)[1]); des = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', casa)[1])
cab = f"""<link rel="canonical" href="{SITE}/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="ProjetIQ">
<meta property="og:title" content="{E(tit)}">
<meta property="og:description" content="{E(des)}">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{SITE}/blog-dores/img/blog.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": [ORG, {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "ProjetIQ", "inLanguage": "pt-BR", "publisher": {"@id": ORG["@id"]}}]}, ensure_ascii=False)}</script>"""
casa, n = re.subn(r'<meta name="robots"[^>]*>', lambda _: cab, casa); assert n == 1
(SAIDA / "index.html").write_text(casa, encoding="utf-8")

# ---------- acabamento em todas as páginas ----------
MEDICAO = """<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s);j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-T8BT32NW');</script>\n"""
# Conversões do Google Ads: o Tag Manager espera estes dois eventos (sem dados pessoais).
CLIQUE_ZAP = """<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||!/^(wa\\.me|(\\w+\\.)?whatsapp\\.com)$/.test(a.hostname))return;var s=a.closest('section[id],header,footer');(window.dataLayer=window.dataLayer||[]).push({event:'whatsapp_click',location:s?(s.id||s.tagName.toLowerCase()):'page',link_url:a.origin+a.pathname});},true);</script>\n"""
REGISTROU = "if(!r.ok)throw 0;"
LEAD = REGISTROU + "if(!window.leadAvisado){window.leadAvisado=1;(window.dataLayer=window.dataLayer||[]).push({event:'lead_captured',form_id:'quiz',transaction_id:Date.now()+'-'+Math.random().toString(16).slice(2),currency:'BRL'});}"
# Menu do topo, igual em todas as páginas (pedido do João em 02/01/2027).
MENU = [("sobre", "Sobre"), ("servicos", "Serviços"), ("metodologia", "Metodologia"), ("blog", "Blog")]
MENU_CSS = (AQUI / "menu.css").read_text(encoding="utf-8")
with open(SAIDA / "blog-dores" / "estilo.css", "a", encoding="utf-8") as f:
    f.write("\n" + MENU_CSS)

def com_menu(t, caminho):
    atual = lambda u: ' aria-current="page"' if caminho == u else ' aria-current="true"' if u == "blog" and caminho.startswith("blog/") else ""
    links = "".join(f'<a href="/{u}"{atual(u)}>{n}</a>' for u, n in MENU)
    t, n = re.subn(r'(<nav aria-label="Principal">).*?(<a class="botao"[^>]*>Conversar</a>)\s*</nav>',
                   lambda m: f'{m[1]}<div class="menu">{links}</div>{m[2]}</nav>', t, count=1, flags=re.S)
    assert n == 1, caminho
    if caminho == "index":
        t = t.replace("</head>", f"<style>{MENU_CSS}</style>\n</head>", 1)
    return t

paginas = sorted(SAIDA.rglob("*.html"))
for p in paginas:
    t = p.read_text(encoding="utf-8")
    t = com_menu(rodape_completo(t).replace(logo, LOGO), p.relative_to(SAIDA).with_suffix("").as_posix())
    t = t.replace("</title>", "</title>\n" + ICONES, 1)
    t = re.sub(r'<a href="' + re.escape(SITE) + r'(/[^"]*|)"', lambda m: f'<a href="{m[1] or "/"}"', t)
    if MODO == "oficial":
        t = t.replace("</head>", MEDICAO + CLIQUE_ZAP + "</head>", 1)
        if p == SAIDA / "index.html":
            assert t.count(REGISTROU) == 1; t = t.replace(REGISTROU, LEAD)
    else:
        t = re.sub(r'<link rel="canonical"[^>]*>\n?', "", t)
        t, n = re.subn(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex,nofollow">', t); assert n == 1, p
    if PREFIXO != "/":
        t = re.sub(r'((?:href|src|data-base)=")/(?!/)', lambda m: m[1] + PREFIXO, t)
    p.write_text(t, encoding="utf-8")
(SAIDA / ".nojekyll").write_text("")
(SAIDA / "manifest.webmanifest").unlink()
if MODO == "oficial":
    (SAIDA / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /obrigado\n\nSitemap: {SITE}/sitemap.xml\n")
    urls = [("/", None), ("/blog", None), ("/blog/dores-do-dono", None)] + [("/" + n, None) for n in INSTITUCIONAIS if n != "obrigado"] + [("/blog/" + s, None) for s in sorted(slugs_novos - {"dores-do-dono"})] + [("/blog/" + a["slug"], max(a["modified_gmt"], a["date_gmt"])[:10]) for a in ARTS]
    (SAIDA / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls) + "</urlset>\n", encoding="utf-8")
shutil.rmtree(tmp, ignore_errors=True)
print(MODO, len(paginas), "páginas;", len(ARTS), "artigos do acervo;", sum(soltos.values()), "links para páginas que não existem viraram texto")
