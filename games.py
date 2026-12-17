import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Ловец шариков", layout="centered")

html = """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
body{margin:0;background:#0d0d15;display:flex;flex-direction:column;align-items:center;color:#fff;font-family:sans-serif;overflow:hidden;touch-action:none}
canvas{width:100%;max-width:600px;border:3px solid #2a2a4a;border-radius:12px;box-sizing:border-box}
#ui{display:flex;justify-content:space-between;align-items:center;width:100%;max-width:600px;margin-bottom:8px;font-size:15px;font-weight:bold;background:rgba(255,255,255,0.08);padding:8px 12px;border-radius:8px;box-sizing:border-box}
button{background:rgba(255,255,255,0.15);border:none;color:#fff;padding:4px 8px;border-radius:6px;cursor:pointer}
</style></head><body>
<div id="ui">
  <div>Очки: <span id="sc">0</span> (<span style="color:#4ecca3">Рекорд: <span id="bs">0</span></span>)</div>
  <div style="color:#ffd369">Ур.<span id="lv">1</span>: <span id="wn">Космос</span></div>
  <div>Жизни: <span id="li">5</span> <button id="mb">Звук: ВКЛ</button></div>
</div>
<canvas id="c" width="600" height="500"></canvas>
<script>
const c=document.getElementById('c'),x=c.getContext('2d'),el=id=>document.getElementById(id);
let sc=0,li=5,lv=1,st=0,lt=0,cd=0,cb=0,mt=0,hs=JSON.parse(localStorage.getItem('bSc')||'[]');
el('bs').textContent=hs.length?hs[0].s:0;
let ac=null;
function tone(f,t,d,v,sl){
  if(mt)return;if(!ac)ac=new(window.AudioContext||window.webkitAudioContext)();if(ac.state==='suspended')ac.resume();
  const o=ac.createOscillator(),g=ac.createGain();o.type=t;o.frequency.setValueAtTime(f,ac.currentTime);
  if(sl)o.frequency.exponentialRampToValueAtTime(sl,ac.currentTime+d);
  g.gain.setValueAtTime(v||0.15,ac.currentTime);g.gain.exponentialRampToValueAtTime(0.001,ac.currentTime+d);
  o.connect(g);g.connect(ac.destination);o.start();o.stop(ac.currentTime+d);
}
el('mb').onclick=()=>{mt=!mt;el('mb').textContent=mt?'Звук: ВЫКЛ':'Звук: ВКЛ'};
const W=[
  {n:"Космос",t:"#0b0c10",b:"#1f2833",p:"#fff",d:1},
  {n:"Неон",t:"#1a0b2e",b:"#3b185f",p:"#00f5d4",d:1},
  {n:"Матрица",t:"#021406",b:"#082e12",p:"#00ff41",d:1},
  {n:"Пустыня",t:"#3d1e08",b:"#7a3b0e",p:"#ffd166",d:0.5},
  {n:"Вулкан",t:"#2b0505",b:"#5c0a0a",p:"#ff5400",d:-1.5}
];
const p={w:130,h:15,x:235,y:470},cl=['#4ecca3','#ffd369','#00adb5','#a8d8ea','#ff9a9e'];
let bl=new Array(),pt=new Array(),bg=new Array();
for(let i=0;i<50;i++)bg.push({x:Math.random()*600,y:Math.random()*500,s:Math.random()*2+1,v:Math.random()+0.4});
const gw=()=>W[(lv-1)%W.length];
function mv(cx){const r=c.getBoundingClientRect();p.x=Math.max(0,Math.min(600-p.w,(cx-r.left)*(600/r.width)-p.w/2))}
c.onmousemove=e=>{if(st===1)mv(e.clientX)};
c.ontouchstart=e=>{e.preventDefault();if(st!==1)rst();else if(e.touches[0])mv(e.touches[0].clientX)};
c.ontouchmove=e=>{e.preventDefault();if(st===1&&e.touches[0])mv(e.touches[0].clientX)};
c.onclick=()=>{if(st!==1)rst()};
function end(){
  st=2;c.style.cursor='pointer';tone(200,'triangle',0.4,0.2,80);
  if(sc>0){hs.push({s:sc,l:lv});hs.sort((a,b)=>b.s-a.s);hs=hs.slice(0,5);localStorage.setItem('bSc',JSON.stringify(hs));el('bs').textContent=hs[0].s}
}
function boom(bx,by,col){for(let i=0;i<10;i++)pt.push({x:bx,y:by,vx:(Math.random()-0.5)*6,vy:(Math.random()-0.5)*6,c:col,a:1})}
function upd(){
  bg.forEach(s=>{s.y+=s.v*gw().d*(1+lv*0.08);if(s.y>500)s.y=0;if(s.y<0)s.y=500});
  if(st!==1)return;if(lt>0)lt--;if(cd>0)cd--;
  if(cd<=0){
    let bm=Math.random()<Math.min(0.3,0.1+(lv-1)*0.03),r=bm?14:15;
    bl.push({x:Math.random()*(600-r*2)+r,y:-r,r:r,v:Math.random()*0.7+1.4+(lv-1)*0.35,c:bm?'#ff2e63':cl[Math.floor(Math.random()*5)],bm:bm});
    cd=Math.max(35,75-(lv-1)*5);
  }
  for(let i=bl.length-1;i>=0;i--){
    let b=bl[i];b.y+=b.v;
    if(b.y+b.r>=p.y&&b.y-b.r<=p.y+p.h&&b.x+7>=p.x&&b.x-7<=p.x+p.w){
      if(b.bm){cb=0;li--;el('li').textContent=li;boom(b.x,b.y,'#ff2e63');tone(130,'sawtooth',0.3,0.2,40);if(li<=0)end()}
      else{
        cb++;sc+=10;el('sc').textContent=sc;boom(b.x,b.y,b.c);tone(Math.min(900,350+cb*35),'sine',0.15,0.15,600);
        let nl=Math.floor(sc/100)+1;
        if(nl>lv){lv=nl;el('lv').textContent=lv;el('wn').textContent=gw().n;lt=90;p.w=Math.max(70,130-(lv-1)*5);bl=bl.filter(z=>!z.bm);tone(660,'sine',0.3,0.2,880)}
      }
      bl.splice(i,1);continue;
    }
    if(b.y-b.r>500){if(!b.bm){cb=0;li--;el('li').textContent=li;tone(200,'triangle',0.2,0.15,100);if(li<=0)end()}bl.splice(i,1)}
  }
  for(let i=pt.length-1;i>=0;i--){pt[i].x+=pt[i].vx;pt[i].y+=pt[i].vy;pt[i].a-=0.04;if(pt[i].a<=0)pt.splice(i,1)}
}
function drw(){
  const w=gw(),g=x.createLinearGradient(0,0,0,500);g.addColorStop(0,w.t);g.addColorStop(1,w.b);x.fillStyle=g;x.fillRect(0,0,600,500);
  x.fillStyle=w.p;x.globalAlpha=0.5;bg.forEach(s=>{x.beginPath();x.arc(s.x,s.y,s.s,0,7);x.fill()});x.globalAlpha=1;
  x.fillStyle='#e94560';x.beginPath();x.roundRect(p.x,p.y,p.w,p.h,8);x.fill();
  bl.forEach(b=>{
    x.beginPath();x.arc(b.x,b.y,b.r,0,7);x.fillStyle=b.c;x.fill();
    if(b.bm){x.strokeStyle='#fff';x.lineWidth=2;x.beginPath();x.moveTo(b.x-5,b.y-5);x.lineTo(b.x+5,b.y+5);x.moveTo(b.x+5,b.y-5);x.lineTo(b.x-5,b.y+5);x.stroke()}
  });
  pt.forEach(q=>{x.save();x.globalAlpha=q.a;x.fillStyle=q.c;x.beginPath();x.arc(q.x,q.y,3,0,7);x.fill();x.restore()});
  if(st===0){
    x.fillStyle='rgba(0,0,0,0.65)';x.fillRect(0,0,600,500);
    x.fillStyle='#fff';x.font='bold 34px sans-serif';x.textAlign='center';x.fillText('ЛОВЕЦ ШАРИКОВ',300,165);
    x.fillStyle='#4ecca3';x.beginPath();x.roundRect(200,220,200,56,12);x.fill();
    x.fillStyle='#0d0d15';x.font='bold 22px sans-serif';x.fillText('ИГРАТЬ',300,256);
    x.fillStyle='#aaa';x.font='15px sans-serif';x.fillText('Ловите цветные шары и избегайте красных бомб',300,325);
  }
  if(lt>0&&st===1){x.fillStyle='#ffd369';x.font='bold 32px sans-serif';x.textAlign='center';x.fillText('УРОВЕНЬ '+lv+': '+w.n,300,240)}
  if(st===2){
    x.fillStyle='rgba(0,0,0,0.85)';x.fillRect(0,0,600,500);x.fillStyle='#fff';x.font='bold 34px sans-serif';x.textAlign='center';x.fillText('ИГРА ОКОНЧЕНА',300,80);
    x.font='20px sans-serif';x.fillStyle='#ffd369';x.fillText('Счет: '+sc+' (Уровень '+lv+')',300,120);
    x.fillStyle='#4ecca3';x.fillText('ТАБЛИЦА РЕКОРДОВ',300,170);
    hs.forEach((m,i)=>{x.fillStyle=m.s===sc?'#ffd369':'#fff';x.fillText((i+1)+'. '+m.s+' очков (Ур. '+m.l+')',300,205+i*28)});
    x.fillStyle='#4ecca3';x.beginPath();x.roundRect(180,375,240,48,10);x.fill();
    x.fillStyle='#0d0d15';x.font='bold 18px sans-serif';x.fillText('ИГРАТЬ СНОВА',300,405);
  }
}
function rst(){sc=0;li=5;lv=1;st=1;lt=0;cd=0;cb=0;p.w=130;bl=new Array();pt=new Array();el('sc').textContent=0;el('li').textContent=5;el('lv').textContent=1;el('wn').textContent=gw().n;c.style.cursor='none';tone(440,'sine',0.2,0.15,660)}
function lp(){upd();drw();requestAnimationFrame(lp)}lp();
</script></body></html>"""

components.html(html, height=600)

