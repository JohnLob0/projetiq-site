"""Gera a imagem de compartilhamento (1200x630) de cada página com o Chrome sem janela. Rode antes do montar.py."""
import subprocess,tempfile,html,shutil,concurrent.futures as c
from pathlib import Path
import montar as m
P=m.P;I=P/'img';I.mkdir(exist_ok=True);T=Path(tempfile.mkdtemp());CH=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
(T/'e.css').write_text(m.estilo,encoding='utf8')
base=m.script[:m.script.index('/* O fio do blog')]
COR={'fila':('#2B2B28','#F4EFE6','LARANJA2'),'bastao':('#F4EFE6','#2B2B28','LARANJA'),'prazo':('#B25817','#FFFAF2','CREME'),'equipe':('#EAE2D4','#2B2B28','LARANJA'),'logo':('#F4EFE6','#2B2B28','LARANJA')}
def faz(nome,titulo,forma):
    f,x,l=COR[forma];simb='#FFFAF2' if forma=='prazo' else '#E58A44' if forma=='fila' else '#B25817'
    h=f'''<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="e.css"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Reenie+Beanie"><style>html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:{f};color:{x}}}.logo{{position:absolute;left:64px;top:52px;width:220px}}.simbolo{{fill:{simb}!important}}h1{{position:absolute;left:64px;bottom:60px;width:{760 if len(titulo)>60 else 700}px;margin:0;font:400 {58 if len(titulo)>60 else 76}px/1.08 Titulo!important;letter-spacing:-.02em}}svg.fio{{position:absolute;left:0;top:24px;width:1200px;height:330px;--traco:7}}</style>{m.logo}<svg class="fio" id="f"><path/><path/></svg><h1>{html.escape(titulo)}</h1><script>{base}fio($('f'),{{forma:'{forma}',p:0,enche:.86,x:.73,seta:false,de:{l},para:{l}}});}}</script>'''
    (T/f'{nome}.html').write_text(h,encoding='utf8');d=T/('u'+nome)
    subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run',f'--user-data-dir={d}','--window-size=1200,630','--virtual-time-budget=3000',f'--screenshot={I/(nome+".png")}',(T/f'{nome}.html').as_uri()],timeout=50,capture_output=True)
    return nome,(I/f'{nome}.png').exists()
L=[('blog','O que o dono pensa e não fala.','logo')]+[(a['slug'],a['titulo'],a['no']) for a in m.ARTS]
with c.ThreadPoolExecutor(3) as x:print(list(x.map(lambda a:faz(*a),L)))
shutil.rmtree(T,ignore_errors=True)
