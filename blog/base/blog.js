/* O fio do blog: nas listas, solta com a rolagem; no artigo, solta conforme a leitura avança. */
const vivos=new Set(),olho=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting?vivos.add(e.target):vivos.delete(e.target)),{rootMargin:'80px'});
document.querySelectorAll('svg.fio').forEach(s=>olho.observe(s));
const passou=(el,a,b)=>{const r=el.getBoundingClientRect();return lim((innerHeight*a-(r.top+r.height/2))/(innerHeight*(a-b)));};
const texto=$('texto'),P=new Map();
let ini=0;
function quadro(t){
  ini=ini||t;const s=(t-ini)/1000,peq=innerWidth<=820;
  for(const el of vivos){
    const modo=el.dataset.modo;let alvo;
    if(calmo)alvo=modo==='leitura'?1:0;
    else if(modo==='abre')alvo=Math.max(s>3&&s<6?1:0,lim((scrollY-40)/(innerHeight*.4)));
    else if(modo==='leitura'&&!peq){const r=texto.getBoundingClientRect();alvo=lim((innerHeight*.35-r.top)/(r.height-innerHeight*.5));}
    else if(modo==='leitura')alvo=suave(lim(scrollY/(innerHeight*.7)));
    else alvo=suave(passou(el,.6,.25));
    const p=calmo?alvo:(P.get(el)??alvo)+(alvo-(P.get(el)??alvo))*.08;P.set(el,p);
    const escuro=el.closest('.escuro'),cor=el.closest('.cor');
    fio(el,{forma:el.dataset.forma,p,enche:.9,seta:true,margem:modo==='abre'||peq?24:6,ponta:peq?11:12,de:cor?CREME:escuro?LARANJA2:LARANJA,para:cor?CREME:escuro?LILAS:ROXO,t:calmo?undefined:t/1000,desenho:modo==='abre'&&!calmo?suave(lim(s/2)):1});
  }
  requestAnimationFrame(quadro);
}
requestAnimationFrame(quadro);
document.querySelectorAll('.modelo button').forEach(b=>b.onclick=async()=>{
  const pre=b.closest('.modelo').querySelector('pre');
  try{await navigator.clipboard.writeText(pre.textContent);b.textContent='Copiado';}
  catch{getSelection().selectAllChildren(pre);b.textContent='Selecionado: use Ctrl+C';}
  setTimeout(()=>b.textContent='Copiar',2500);
});
const guia=[...document.querySelectorAll('.aLado nav a')];
if(guia.length)addEventListener('scroll',()=>{const at=guia.filter(a=>document.getElementById(a.hash.slice(1)).getBoundingClientRect().top<innerHeight*.4).pop();guia.forEach(a=>a===at?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));},{passive:true});
