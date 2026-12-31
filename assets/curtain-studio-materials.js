/* BAMDAR — visual textile library and photo-window fine alignment */
(()=>{
 const api=window.BamdarCurtainStudio;if(!api)return;
 const colors=document.getElementById('colors');if(!colors)return;
 const section=colors.closest('.section');if(!section)return;
 const root=document.createElement('section');root.className='material-library';root.innerHTML='<div class="material-head"><strong>کتابخانه نمونه‌های پارچه و دکور</strong><small>انتخاب تصویری</small></div><div class="material-tabs" role="tablist"></div><div class="material-grid"></div><p class="material-disclaimer">بافت‌ها و نمونه‌های این کتابخانه شبیه‌سازی دیجیتال برای انتخاب اولیه هستند؛ رنگ و بافت نهایی باید با نمونه واقعی پارچه در فروشگاه تطبیق داده شود.</p>';
 section.appendChild(root);
 const categories=[
  {id:'fabric',name:'پارچه اصلی',items:[
   ['linen','کتان بافت‌دار','ظاهر طبیعی و مات'],['velvet','مخمل','سطح نرم و لوکس'],['jacquard','ژاکارد','طرح برجسته کلاسیک'],['satin','ساتن','سطح لطیف و براق'],['embroidered','گلدوزی','طرح ظریف تزئینی'],['textured','بافت مدرن','بافت هندسی ملایم']
  ]},
  {id:'sheer',name:'حریر',items:[['sheer','حریر ساده','نورگذر و سبک','white'],['sheer','حریر شیری','لطیف و گرم','ivory'],['sheer','حریر طوسی','خنثی و مدرن','gray'],['sheer','حریر بافت‌دار','بافت ریز','linen']]},
  {id:'lining',name:'آستر',items:[['lining','آستر سفید','پوشش استاندارد','white'],['lining','آستر شیری','پوشش گرم','ivory'],['lining','آستر طوسی','پوشش خنثی','gray'],['blackout','بلک‌اوت','تاریکی بیشتر','blackout']]},
  {id:'sideValance',name:'کناره و والان',items:[['sideValance','کلاسیک','کناره و والان','classic'],['sideValance','مدرن','خطوط ساده','modern'],['sideValance','سلطنتی','فرم پرکار','royal'],['sideValance','فقط کناره','بدون والان','side']]},
  {id:'cornice',name:'کتیبه',items:[['cornice','ساده','فرم مینیمال','simple'],['cornice','پارچه‌ای','پوشش پارچه‌ای','upholstered'],['cornice','چوبی','ظاهر چوب طبیعی','wood']]}
 ];
 const tabs=root.querySelector('.material-tabs'),grid=root.querySelector('.material-grid');let active='fabric',selectedPattern='linen';
 const makePattern=(type)=>{
  const tile=document.createElement('canvas');tile.width=tile.height=96;const c=tile.getContext('2d'),base=api.getColor();c.fillStyle=base;c.fillRect(0,0,96,96);
  const rgba=(a)=>{const n=parseInt(base.slice(1),16);return 'rgba('+((n>>16)&255)+','+((n>>8)&255)+','+(n&255)+','+a+')'};
  if(type==='linen'||type==='textured'){for(let i=0;i<96;i+=4){c.strokeStyle=i%8?rgba(.18):rgba(.35);c.lineWidth=1;c.beginPath();c.moveTo(i,0);c.lineTo(i,96);c.stroke();c.beginPath();c.moveTo(0,i);c.lineTo(96,i);c.stroke()}}
  if(type==='velvet'||type==='satin'){const g=c.createLinearGradient(0,0,96,0);g.addColorStop(0,rgba(.45));g.addColorStop(.24,'rgba(255,255,255,.42)');g.addColorStop(.5,rgba(.1));g.addColorStop(.72,'rgba(255,255,255,.25)');g.addColorStop(1,rgba(.4));c.fillStyle=g;c.fillRect(0,0,96,96)}
  if(type==='jacquard'||type==='embroidered'){for(let y=12;y<96;y+=24)for(let x=12;x<96;x+=24){c.strokeStyle=rgba(.55);c.lineWidth=2;c.beginPath();c.moveTo(x,y-9);c.quadraticCurveTo(x+12,y,x,y+9);c.quadraticCurveTo(x-12,y,x,y-9);c.stroke();c.beginPath();c.arc(x,y,2,0,Math.PI*2);c.fillStyle=rgba(.6);c.fill()}}
  if(type==='sheer'){c.fillStyle='rgba(255,255,255,.28)';c.fillRect(0,0,96,96);for(let x=0;x<96;x+=5){c.strokeStyle='rgba(255,255,255,.8)';c.beginPath();c.moveTo(x,0);c.lineTo(x,96);c.stroke()}}
  return api.canvas.getContext('2d').createPattern(tile,'repeat');
 };
 function renderCards(){
  grid.innerHTML='';const cat=categories.find(x=>x.id===active);
  cat.items.forEach((it,i)=>{const [kind,name,desc,value]=it;const b=document.createElement('button');b.type='button';b.className='material-card';b.innerHTML='<span class="material-sample '+(kind==='blackout'?'blackout':kind)+'"></span><span><b>'+name+'</b><small>'+desc+'</small></span>';
   const isActive=active==='fabric'?selectedPattern===kind:document.getElementById(active)?.value===value;b.classList.toggle('active',!!isActive);
   b.addEventListener('click',()=>{
    if(active==='fabric'){selectedPattern=kind;api.setPattern(makePattern(kind));}
    else{const select=document.getElementById(active);if(select){select.value=value;select.dispatchEvent(new Event('change',{bubbles:true}));document.querySelectorAll('[data-layer="'+active+'"]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.value===value)));}}
    renderCards();
   });grid.appendChild(b);
  });
 }
 categories.forEach(cat=>{const b=document.createElement('button');b.type='button';b.className='material-tab'+(cat.id===active?' active':'');b.textContent=cat.name;b.setAttribute('role','tab');b.setAttribute('aria-selected',String(cat.id===active));b.addEventListener('click',()=>{active=cat.id;tabs.querySelectorAll('button').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-selected',String(x===b))});renderCards()});tabs.appendChild(b)});
 renderCards();api.setPattern(makePattern(selectedPattern));
 const order=document.getElementById('orderBtn');if(order)order.onclick=()=>{
  const val=id=>document.getElementById(id)?.selectedOptions?.[0]?.text||'—';
  const info=['درخواست طراحی پرده بامدار','مدل: '+val('model'),'جنس پارچه: '+categories[0].items.find(x=>x[0]===selectedPattern)?.[1],'رنگ: '+(document.querySelector('[data-color][aria-pressed="true"]')?.getAttribute('aria-label')||'کرم'),'آستر: '+val('lining'),'حریر: '+val('sheer'),'کناره و والان: '+val('sideValance'),'کتیبه: '+val('cornice'),'دکور: '+val('decor'),'عرض: '+document.getElementById('width')?.value+' متر','ارتفاع: '+document.getElementById('height')?.value+' متر','محل نصب: '+val('mountType'),'یراق: '+val('hardwareType'),'قد پرده: '+val('dropType'),'لطفاً برای بررسی طرح و اعلام قیمت راهنمایی کنید.'].join(String.fromCharCode(10));
  window.open('https://wa.me/?text='+encodeURIComponent(info),'_blank','noopener');
 };
 // Four-corner photo alignment instructions; the handles are rendered by the photo canvas.
 const photo=document.getElementById('photo'),mark=document.getElementById('markBtn'),stage=document.querySelector('.canvas-wrap');
 if(photo&&stage){const help=document.createElement('div');help.className='photo-adjust-help';help.textContent='پس از انتخاب محدوده پنجره، چهار دستگیره طلایی گوشه‌ها ظاهر می‌شوند. هر گوشه را جداگانه بکش تا کادر پرده دقیق‌تر با پنجره عکس هماهنگ شود.';photo.closest('.section')?.appendChild(help)}
 if(mark)mark.textContent='انتخاب / اصلاح محدوده پنجره';
 // Ensure selected textile remains visible in the main color swatch when color changes.
 colors.addEventListener('click',()=>{if(active==='fabric')api.setPattern(makePattern(selectedPattern))});
 // Keep the sample room/photo mode and material state independent.
 const sample=document.getElementById('sampleBtn');if(sample)sample.addEventListener('click',()=>{setTimeout(()=>api.render(),0)});
})();
