"""Monta o site com o blog. Uso: python site-blog/montar.py
saida/avaliacao: link provisório, escondido do Google. saida/oficial: só o blog, pronto para projetiq.com.br."""
import re,json,html,shutil,unicodedata
from pathlib import Path
from datetime import datetime
P=Path(__file__).parent;B=P/'base';SITE='https://www.projetiq.com.br';DATA='2026-12-30'
ZAP='https://wa.me/551151928178?text=Oi!%20Vi%20o%20site%20da%20ProjetIQ%20e%20quero%20conversar%20sobre%20a%20minha%20opera%C3%A7%C3%A3o.'
R=lambda p:p.read_text(encoding='utf8');E=lambda s:html.escape(s,quote=True)
NOS={'fila':('Fila no fundador','Quando tudo espera o seu ok.'),'bastao':('Passagem de bastão','Quando o combinado não chega em quem vai fazer.'),
     'prazo':('Prazo no escuro','Quando você descobre o atraso, ou o prejuízo, tarde demais.'),'equipe':('Entrada de equipe','Quando quem chega se perde e quem sai leva tudo.')}
home=R(B/'home.html');logo=R(B/'logo.svg')
def um(t,a,b):
    assert t.count(a)==1,(t.count(a),a[:80]);return t.replace(a,b)
MESES='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
d=datetime.fromisoformat(DATA);DATA_BR=f'{d.day} de {MESES[d.month-1]} de {d.year}'
slugify=lambda s:re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).strip('-')

def ler(p):
    cab,corpo=R(p).split('\n\n',1);a=dict(l.split(': ',1) for l in cab.split('\n'))
    a['slug']=p.stem.split('-',1)[1];corpo,*faq=re.split(r'^\?\? ',corpo,flags=re.M)
    a['corpo']=corpo.strip();a['faq']=[f.strip().split('\n',1) for f in faq];a['min']=max(1,round(len(R(p).split())/200));return a
ARTS=[ler(p) for p in sorted((P/'artigos').glob('*.md'))];POR={a['slug']:a for a in ARTS}

def linha(s,url):
    s=html.escape(s,quote=False)
    s=re.sub(r'\[\[([^|]+)\|([^\]]+)\]\]',lambda m:f'<a href="{url(POR[m[1]]["slug"])}">{m[2]}</a>',s)
    s=re.sub(r'\[([^\]]+)\]\(acervo:([^)]+)\)',rf'<a href="{SITE}/blog/\2">\1</a>',s)
    return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
def corpo(a,url):
    out,toc=[],[];L=lambda s:linha(s,url)
    blocos=re.split(r'(:::modelo .*?\n:::)',a['corpo'],flags=re.S)
    n=0
    for b in blocos:
        if b.startswith(':::modelo'):
            tit,txt=b[10:-4].split('\n',1);out.append(f'<section class="modelo" aria-label="{E(tit)}"><header><strong>{E(tit)}</strong><button type="button">Copiar</button></header><pre>{html.escape(txt.strip(),quote=False)}</pre></section>');continue
        for x in filter(None,(y.strip() for y in b.split('\n\n'))):
            ls=x.split('\n')
            if x.startswith('### '):out.append(f'<h3>{L(x[4:])}</h3>')
            elif x.startswith('## '):i=slugify(x[3:]);toc.append((i,x[3:]));out.append(f'<h2 id="{i}">{L(x[3:])}</h2>')
            elif x.startswith('- '):out.append('<ul>'+''.join(f'<li>{L(l[2:])}</li>' for l in ls)+'</ul>')
            elif x.startswith('> '):out.append(f'<p class="aviso">{L(x[2:])}</p>')
            elif x.startswith('|'):
                c=[[q.strip() for q in l.strip('|').split('|')] for l in ls];h,r=c[0],c[2:]
                out.append('<div class="tab"><table><thead><tr>'+''.join(f'<th scope="col">{L(q)}</th>' if q else '<td></td>' for q in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<th scope="row">{L(q)}</th>' if not k else f'<td>{L(q)}</td>' for k,q in enumerate(l))+'</tr>' for l in r)+'</tbody></table></div>')
            else:
                out.append(f'<p>{L(" ".join(ls))}</p>');n+=1
                if n==2:out.append(f'<p class="dor">“{E(a["dor"])}”</p>')
    return '\n'.join(out),toc

estilo=re.search(r'<style>(.*?)</style>',home,re.S)[1]+'\n'+R(B/'blog.css')
js=home[home.index("const $=id=>document.getElementById(id)"):];ut=js[:js.index('\n\n')]
f1=home.index('/* Formas do fio.');f2=home.index('/* ----- abertura')
script='{\n'+ut+'\n'+home[f1:f2]+R(B/'blog.js')+'}\n'
fio=lambda forma,modo:f'<svg class="fio" data-forma="{forma}" data-modo="{modo}" aria-hidden="true"><path/><path/></svg>'
ORG={"@type":"Organization","@id":SITE+"/#organization","name":"ProjetIQ","url":SITE,"logo":{"@type":"ImageObject","url":SITE+"/projetiq-logo-horizontal.png"},"sameAs":["https://www.linkedin.com/company/projetiq/","https://www.instagram.com/projetiq/"]}

def montar(modo):
    of=modo=='oficial';D=P/'saida'/modo;shutil.rmtree(D,ignore_errors=True);(D/'blog').mkdir(parents=True)
    def pagina(dentro,titulo,desc,url,tipo,ld,img,miolo,extra=''):
        raiz='/' if of else ('../' if dentro else './');casa=raiz if of else raiz+'index.html';blog='/blog' if of else raiz+'blog.html';est='/blog-dores/' if of else raiz+'blog/'
        foto=(SITE+'/blog-dores/' if of else est)+f'img/{img}.png'
        cab=f'<link rel="canonical" href="{url}">\n<meta name="robots" content="index,follow,max-image-preview:large">' if of else '<meta name="robots" content="noindex,nofollow">'
        busca='' if of else f'\n<meta name="claude:search" content="Blog da ProjetIQ, consultoria de operação para agências, software houses e SaaS. {E(titulo)}. Página com o fio cheio de nós do site, que se solta conforme a leitura.">'
        og=f'<meta property="og:type" content="{tipo}">\n<meta property="og:locale" content="pt_BR">\n<meta property="og:site_name" content="ProjetIQ">\n<meta property="og:title" content="{E(titulo)}">\n<meta property="og:description" content="{E(desc)}">\n<meta property="og:image" content="{foto}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">'+(f'\n<meta property="og:url" content="{url}">' if of else '')
        fonte='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Reenie+Beanie&display=swap"'
        nav=''.join(f'<a href="{casa}#{i}">{n}</a>' for i,n in(('nos','Os nós'),('metodo','Como funciona'),('quem','Quem cuida'),('duvidas','Dúvidas')))
        atual=' aria-current="page"' if not dentro else ''
        rod=home[home.index('<footer'):home.index('</footer>')+9]
        return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)}</title>{busca}
<meta name="description" content="{E(desc)}">
{cab}
{og}{extra}
<meta name="theme-color" content="#F4EFE6">
<link rel="preconnect" href="https://fonts.googleapis.com">
{fonte} media="print" onload="this.media='all'">
<noscript>{fonte}></noscript>
<link rel="stylesheet" href="{est}estilo.css">
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":ld},ensure_ascii=False)}</script>
</head>
<body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header class="topo faixa">
  <a href="{casa}" aria-label="ProjetIQ, início">{logo}</a>
  <nav aria-label="Principal">{nav}<a href="{blog}"{atual}>Blog</a><a class="botao" href="{casa}#conversa">Conversar</a></nav>
</header>
<main id="conteudo">
{miolo.replace('{CASA}',casa).replace('{BLOG}',blog)}
</main>
{rod}
<script src="{est}blog.js"></script>
</body>
</html>
'''
    # endereço de um artigo visto do blog (d=0) ou de outro artigo (d=1)
    link=lambda dentro:(lambda s:f'/blog/{s}' if of else ('' if dentro else './blog/')+s+'.html')
    item=lambda a,u:f'<li><h3><a href="{u(a["slug"])}">{E(a["titulo"])}</a></h3><p>{E(a["desc"])}</p><small>{a["min"]} min de leitura</small></li>'
    convite='''<section class="bFim cor faixa"><div class="dentro">
  <h2>{PERGUNTA}</h2>
  <div><p>São nove perguntas sobre o dia a dia da empresa. No fim, você vê qual nó está mais apertado e por onde começar.</p>
  <div class="acoes"><a class="botao" href="{CASA}#diagnostico">Descobrir onde está o meu nó</a><a class="elo" href="'''+ZAP+'''" target="_blank" rel="noopener">Conversar no WhatsApp</a></div></div>
</div></section>'''
    u=link(0);c=ARTS[0]
    grupos=''.join(f'<section class="bNo" id="{k}"><div><h2>{n}</h2><p>{t}</p>{fio(k,"rola")}</div><ul class="bLista">'+''.join(item(a,u) for a in sorted(ARTS,key=lambda x:x is c) if a['no']==k)+'</ul></section>' for k,(n,t) in NOS.items())
    miolo=f'''<section class="bAbre faixa"><div class="dentro"><div><h1>O que o dono pensa e não fala.</h1><p>Um blog de gestão para quem toca agência, software house ou SaaS e sente que a empresa só anda com você por perto.</p></div>{fio('logo','abre')}</div></section>
<section class="bComece escuro faixa"><div class="dentro"><span class="mao">“{E(c['dor'])}”</span><div><h2>{E(c['titulo'])}</h2><p>{E(c['desc'])}</p><a class="botao" href="{u(c['slug'])}">Ler o plano de 30 dias</a></div></div></section>
<div class="faixa"><div class="dentro">{grupos}
<p style="padding-block:0 clamp(48px,6vw,88px)">Procura outro assunto? Veja <a href="{SITE}/blog">todos os artigos do blog da ProjetIQ</a>.</p></div></div>
'''+convite.replace('{PERGUNTA}','Qual desses nós é o seu?')
    burl=SITE+'/blog/dores-do-dono' if of else ''
    ldb=[ORG,{"@type":"CollectionPage","@id":burl+"#pagina","url":burl,"name":"O que o dono pensa e não fala","inLanguage":"pt-BR","publisher":{"@id":ORG["@id"]},"mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":f'{SITE}/blog/{a["slug"]}',"name":a["titulo"]} for i,a in enumerate(ARTS)]}}]
    (D/('blog/dores-do-dono.html' if of else 'blog.html')).write_text(pagina(False,'Blog de gestão para agências, software houses e SaaS | ProjetIQ','Férias que não acontecem, prazo no escuro, promessa que ninguém avisou: artigos diretos para o dono de agência, software house ou SaaS soltar esses nós.',burl,'website',ldb,'blog',miolo),encoding='utf8')
    u=link(1)
    for a in ARTS:
        txt,toc=corpo(a,u);url=f'{SITE}/blog/{a["slug"]}';no=NOS[a['no']][0]
        irm=[x for x in ARTS if x['no']==a['no'] and x is not a];cit=[POR[s] for s in re.findall(r'\[\[([^|]+)\|',a['corpo']) if POR[s] not in irm]
        rel=(irm+cit)[:2]
        toc.append(('perguntas','Perguntas comuns'))
        ld=[ORG,{"@type":"BlogPosting","@id":url+"#artigo","mainEntityOfPage":url,"headline":a['titulo'],"description":a['desc'],"image":f'{SITE}/blog-dores/img/{a["slug"]}.png',"datePublished":DATA,"dateModified":DATA,"articleSection":no,"inLanguage":"pt-BR","wordCount":len(R(next((P/'artigos').glob(f'*-{a["slug"]}.md'))).split()),"author":{"@id":ORG["@id"]},"publisher":{"@id":ORG["@id"]}},
            {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Início","item":SITE+"/"},{"@type":"ListItem","position":2,"name":"Blog","item":SITE+"/blog"},{"@type":"ListItem","position":3,"name":a['titulo'],"item":url}]}]
        miolo=f'''<article class="artigo faixa"><div class="dentro">
<nav class="trilha" aria-label="Você está em"><ol><li><a href="{{CASA}}">Início</a></li><li><a href="{{BLOG}}">Blog</a></li><li><a href="{'/blog/dores-do-dono' if of else '{BLOG}'}#{a['no']}">{no}</a></li></ol></nav>
<header class="aTopo"><h1>{E(a['titulo'])}</h1><p class="bMeta">Equipe ProjetIQ, <time datetime="{DATA}">{DATA_BR}</time>. {a['min']} min de leitura.</p></header>
<div class="aCorpo">
<aside class="aLado"><div>{fio(a['no'],'leitura')}<nav aria-label="Neste artigo"><strong>Neste artigo</strong><ul>{''.join(f'<li><a href="#{i}">{E(t)}</a></li>' for i,t in toc)}</ul></nav></div></aside>
<div class="texto" id="texto">
<div class="curta"><strong>Resposta curta</strong><p>{E(a['curta'])}</p></div>
{txt}
<h2 id="perguntas">Perguntas comuns</h2><div class="perguntas">{''.join(f'<details><summary>{E(q)}{LACO}</summary><p>{linha(r.strip(),u)}</p></details>' for q,r in a['faq'])}</div>
</div></div></div></article>
<section class="aLeia faixa"><div class="dentro"><h2>Continue por aqui</h2><ul class="bLista">{''.join(item(x,u) for x in rel)}</ul></div></section>
'''+convite.replace('{PERGUNTA}','Esse é o seu nó mais apertado?')
        ex=f'\n<meta property="article:published_time" content="{DATA}">\n<meta property="article:section" content="{no}">'
        (D/'blog'/(a['slug']+'.html')).write_text(pagina(True,a['seo']+(' | ProjetIQ' if len(a['seo'])<=51 else ''),a['desc'],url,'article',ld,a['slug'],miolo,ex),encoding='utf8')
    est=D/('blog-dores' if of else 'blog');est.mkdir(exist_ok=True)
    (est/'estilo.css').write_text(estilo,encoding='utf8');(est/'blog.js').write_text(script,encoding='utf8')
    if (P/'img').exists():shutil.copytree(P/'img',est/'img')
    if of:
        urls=[burl]+[f'{SITE}/blog/{a["slug"]}' for a in ARTS]
        (D/'sitemap-novos-artigos.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{x}</loc><lastmod>{DATA}</lastmod></url>\n' for x in urls)+'</urlset>\n',encoding='utf8')
    else:
        h=um(home,'<a href="#duvidas">Dúvidas</a>','<a href="#duvidas">Dúvidas</a><a href="./blog.html">Blog</a>')
        i=h.index('<div class="leia">');i=h.index('<ul>',i)+4;j=h.index('</ul>',i)
        h=h[:i]+'\n'+''.join(f'        <li><a href="./blog/{s}.html">{E(POR[s]["titulo"])}</a></li>\n' for s in('ferias-dono-de-empresa','margem-por-projeto-agencia','desenvolvedor-pediu-demissao'))+'        <li><a href="./blog.html">Todos os artigos</a></li>\n      '+h[j:]
        (D/'index.html').write_text(h,encoding='utf8');(D/'.nojekyll').write_text('')
LACO=re.search(r'const LACO=`(.*?)`',home,re.S)[1]
shutil.rmtree(P/'saida',ignore_errors=True)
for m in('avaliacao','oficial'):montar(m)
