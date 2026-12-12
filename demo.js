(function(){
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-dm]').forEach(root=>{
 const stg=[...root.querySelectorAll('.dm-stage span')], scr=[...root.querySelectorAll('.dm-screen')], panes=[...root.querySelectorAll('.dm-pane')];
 const beats=JSON.parse(root.querySelector('script[type="application/json"]').textContent);
 const items=scr.map(s=>[...s.querySelectorAll('.st')]);
 root.querySelectorAll('[data-to]').forEach(e=>e.dataset.from=e.innerHTML);
 const ptr=scr.map(()=>0);
 const stage=i=>stg.forEach((x,j)=>{x.classList.toggle('on',j===i);x.classList.toggle('done',j<i)});
 const show=(arr,i)=>arr.forEach((x,j)=>x.classList.toggle('on',j===i));
 function reset(){stage(-1);show(scr,-1);show(panes,-1);ptr.fill(0);items.flat().forEach(e=>{e.classList.remove('on');if(e.dataset.type)e.querySelector('.dm-typed').textContent='';});root.querySelectorAll('[data-to]').forEach(e=>e.innerHTML=e.dataset.from);root.querySelectorAll('.mk').forEach(m=>m.classList.remove('on'))}
 function apply(e){e.classList.add('on');if(e.dataset.on){root.querySelectorAll(e.dataset.on).forEach(t=>{if(t.dataset.to!==undefined)t.innerHTML=t.dataset.to;t.classList.add('on')})}}
 async function type(e){const t=e.querySelector('.dm-typed'),txt=e.dataset.type;t.classList.add('dm-typing');for(let i=0;i<=txt.length;i+=2){t.textContent=txt.slice(0,i);await wait(14)}t.textContent=txt;t.classList.remove('dm-typing')}
 async function play(b){stage(b.s);show(scr,b.scr);show(panes,b.p);for(let k=0;k<(b.n||0);k++){const e=items[b.scr][ptr[b.scr]++];if(!e)break;apply(e);if(e.dataset.type)await type(e);await wait(b.gap||650)}await wait(b.wait||900)}
 if(reduce){const last=beats[beats.length-1];items.flat().forEach(e=>{apply(e);if(e.dataset.type)e.querySelector('.dm-typed').textContent=e.dataset.type});stage(stg.length);show(scr,last.scr);show(panes,last.p);return}
 let running=false;
 async function loop(){if(running)return;running=true;while(true){reset();await wait(500);for(const b of beats)await play(b);stage(stg.length);await wait(6000)}}
 new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();loop()}},{threshold:.25}).observe(root);
});
})();
