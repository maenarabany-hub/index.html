// Stories « titre » pour la bulle NOËL : node gen.js
const {chromium}=require('playwright');
const soirs=[
 {n:1,date:'Jeudi 26 novembre',theme:'Jour J'},
 {n:2,date:'Vendredi 27 novembre',theme:'Golden ✨'},
 {n:3,date:'Samedi 28 novembre',theme:''},
];
const html=s=>`<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wdth,wght@1,62.5..100,400&family=Archivo:wdth,wght@112,500&display=block" rel="stylesheet"><style>
*{margin:0;padding:0}body{width:1080px;height:1920px;overflow:hidden;background:#24180F;font-family:'Archivo'}
.bg{position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,#4A3226 0,#2B1D14 45%,#1A110B 100%)}
.dot{position:absolute;border-radius:50%;background:#E9C27A}
.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.tag{font-stretch:112%;font-weight:500;font-size:38px;letter-spacing:4px;text-transform:uppercase;color:#FFF8F0;background:#8B5E3C;padding:12px 28px 10px}
.soir{font-family:'Noto Serif';font-style:italic;font-variation-settings:'wdth' 75;font-size:250px;line-height:1;color:#F4ECE2;margin-top:60px}
.sur{font-size:44px;letter-spacing:6px;color:#E9C27A;margin-top:10px}
.theme{font-family:'Noto Serif';font-style:italic;font-size:110px;color:#E9C27A;margin-top:70px}
.date{font-size:40px;letter-spacing:3px;color:#EADBC8;margin-top:40px;text-transform:uppercase}
.foot{position:absolute;bottom:200px;left:0;right:0;text-align:center;font-size:34px;letter-spacing:3px;color:#CDB79E;text-transform:uppercase}
</style></head><body><div class="bg"></div>
${Array.from({length:70},(_,i)=>{const x=(i*137)%1080,y=(i*251)%1920,r=2+(i%4)*2;return `<div class="dot" style="left:${x}px;top:${y}px;width:${r}px;height:${r}px;opacity:${.25+(i%5)*.12}"></div>`}).join('')}
<div class="c"><div class="tag">Marché de Noël d'Annecy</div><div class="soir">Soir ${s.n}</div><div class="sur">${s.n} / 39</div>${s.theme?`<div class="theme">${s.theme}</div>`:''}<div class="date">${s.date}</div></div>
<div class="foot">Jardin de l'Europe · 18 h – 22 h</div></body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const s of soirs){await p.setContent(html(s),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`${__dirname}/soir-${s.n}.png`});}
await b.close();})();
