{
const $=id=>document.getElementById(id),calmo=matchMedia('(prefers-reduced-motion: reduce)').matches;
const lim=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),suave=t=>t*t*(3-2*t);
/* Formas do fio. Pontos em ordem, como a mão desenharia; a base é a altura por onde o fio entra. */
const FORMAS={
 logo:{base:297,pts:[[78,282],[180,276],[280,270],[420,262],[478,243],[507,195],[487,157],[440,142],[385,155],[330,198],[285,275],[262,370],[276,450],[330,510],[410,532],[500,510],[570,450],[595,385],[585,335],[555,290],[520,265],[475,240],[415,198],[383,130],[408,58],[468,20],[540,8],[620,30],[659,95],[635,172],[580,225],[520,268],[455,325],[415,400],[415,470],[455,535],[520,570],[580,578],[660,560],[735,500],[766,410],[745,325],[690,265],[620,250],[570,265],[552,300],[572,345],[615,360],[680,345],[745,320],[810,311],[905,312]]},
 fila:{base:300,pts:[[60,300],[250,300],[430,310],[560,250],[520,150],[410,140],[350,230],[380,350],[500,420],[620,350],[640,220],[560,90],[400,70],[290,180],[290,340],[390,470],[550,490],[690,400],[720,260],[650,140],[540,170],[480,270],[540,350],[660,330],[790,300],[940,300]]},
 bastao:{base:300,pts:[[60,300],[200,300],[330,250],[440,140],[400,60],[290,80],[270,200],[380,310],[520,400],[640,480],[740,440],[730,320],[610,290],[480,350],[370,470],[260,480],[230,380],[330,300],[480,220],[600,110],[720,90],[750,190],[680,280],[800,300],[940,300]]},
 prazo:{base:300,pts:[[60,300],[200,310],[290,400],[430,480],[600,460],[710,350],[710,220],[610,110],[460,90],[340,170],[310,290],[380,390],[500,410],[610,340],[620,240],[540,180],[440,200],[410,290],[470,335],[540,300],[530,250],[640,400],[780,330],[940,300]]},
 equipe:{base:300,pts:[[60,300],[180,300],[290,280],[300,180],[210,160],[190,260],[290,340],[420,320],[470,210],[390,130],[320,210],[400,330],[540,340],[610,230],[540,140],[460,210],[530,350],[670,350],[740,250],[680,170],[610,240],[680,330],[800,300],[940,300]]},
 meio:{base:300,pts:[[60,300],[220,300],[420,320],[520,240],[460,150],[350,190],[370,310],[520,390],[660,340],[670,230],[580,200],[530,290],[640,330],[780,300],[940,300]]},
 laco:{base:300,pts:[[60,300],[240,300],[440,320],[560,270],[550,170],[450,160],[430,260],[560,320],[760,300],[940,300]]}
};
const N=280;
function curva(p){ /* Catmull-Rom centrípeta simplificada, reamostrada por comprimento */
  const d=[];
  for(let i=0;i<p.length-1;i++){
    const a=p[i-1]||p[i],b=p[i],c=p[i+1],e=p[i+2]||c;
    for(let k=0;k<14;k++){
      const t=k/14,t2=t*t,t3=t2*t;
      d.push([0,1].map(z=>.5*(2*b[z]+(c[z]-a[z])*t+(2*a[z]-5*b[z]+4*c[z]-e[z])*t2+(3*b[z]-a[z]-3*c[z]+e[z])*t3)));
    }
  }
  d.push(p[p.length-1]);
  const s=[0];for(let i=1;i<d.length;i++)s.push(s[i-1]+Math.hypot(d[i][0]-d[i-1][0],d[i][1]-d[i-1][1]));
  const r=[];let j=0;
  for(let i=0;i<=N;i++){
    const q=s[s.length-1]*i/N;while(j<s.length-2&&s[j+1]<q)j++;
    const f=(q-s[j])/((s[j+1]-s[j])||1);r.push([d[j][0]+(d[j+1][0]-d[j][0])*f,d[j][1]+(d[j+1][1]-d[j][1])*f]);
  }
  for(let v=0;v<3;v++){const c=r.map(q=>[...q]);for(let i=1;i<N;i++){const m=Math.min(4,i,N-i);let x=0,y=0;for(let j=-m;j<=m;j++){x+=c[i+j][0];y+=c[i+j][1];}r[i]=[x/(2*m+1),y/(2*m+1)];}}
  return r;
}
for(const f of Object.values(FORMAS)){f.q=curva(f.pts);const X=f.q.map(p=>p[0]),Y=f.q.map(p=>p[1]);f.cx=(Math.min(...X.slice(40,-40))+Math.max(...X.slice(40,-40)))/2;f.topo=Math.min(...Y);f.alt=Math.max(...Y)-f.topo;}

const mistura=(a,b,t)=>`rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*t)).join()})`;
const LARANJA=[178,88,23],ROXO=[102,51,153],CREME=[255,250,242],LARANJA2=[229,138,68],LILAS=[190,160,226];

/* p=0 é o nó feito, p=1 é o fio solto. A ponta direita cede primeiro, como quando alguém puxa. */
function fio(svg,o){
  const w=svg.clientWidth,h=svg.clientHeight;if(!w)return null;
  const f=FORMAS[o.forma],esc=Math.min(h*(o.enche||.86)/f.alt,w*(o.larg||.9)/700),cx=w*(o.x||.5);
  const yb=o.meio?h/2:(h-f.alt*esc)/2+(f.base-f.topo)*esc,p=o.p,n=f.q.length-1;
  const x0=-12,x1=o.seta?w-(o.margem||30):w+12;
  const pontaNo=o.seta?Math.min(x1,cx+(f.q[n][0]-f.cx)*esc):x1;
  let d='',ult;
  for(let i=0;i<=n;i++){
    const u=i/n,k=suave(lim(p*1.6-.6*(1-u))),q=f.q[i];
    let nx=cx+(q[0]-f.cx)*esc,ny=yb+(q[1]-f.base)*esc;
    /* as pontas do nó se esticam até as bordas */
    if(u<.07){const t=1-u/.07;nx+=(x0-nx)*t*t;ny+=(yb-ny)*t;}
    if(u>.93){const t=(u-.93)/.07;nx+=(pontaNo-nx)*t*t;ny+=(yb-ny)*t;}
    const vida=o.t===undefined?0:Math.sin(o.t*1.1+u*9)*(5-2*p)*Math.sin(u*Math.PI);
    const x=nx+(x0+(x1-x0)*u-nx)*k,y=ny+(yb-ny)*k+vida;
    d+=(i?'L':'M')+x.toFixed(1)+' '+y.toFixed(1);ult=[x,y];
  }
  const a=svg.children[0],b=svg.children[1],cor=mistura(o.de||LARANJA,o.para||ROXO,suave(lim((p-.35)/.65)));
  a.setAttribute('d',d);a.style.stroke=b.style.stroke=cor;
  if(o.desenho!==undefined&&o.desenho<1){a.setAttribute('pathLength',1);a.style.strokeDasharray='1 1';a.style.strokeDashoffset=1-o.desenho;}
  else if(a.hasAttribute('pathLength')){a.removeAttribute('pathLength');a.style.strokeDasharray='';}
  const s=o.ponta||13;
  b.setAttribute('d',o.seta&&(o.desenho===undefined||o.desenho>=1)?`M${ult[0]-s} ${ult[1]-s}L${ult[0]} ${ult[1]}L${ult[0]-s} ${ult[1]+s}`:'');
  return {ponta:ult,topo:yb+(f.topo-f.base)*esc,dir:cx+(766-f.cx)*esc,yb,w};
}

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
}
