/* BAMDAR Curtain Studio — guided workflow and control synchronization */
(()=>{
 const panel=document.querySelector('.panel');if(!panel)return;
 const sections=[...panel.querySelectorAll(':scope > .section')];
 if(sections.length<5)return;
 const labels=['فضای شما','مدل پرده','لایه‌ها و دکور','ابعاد و سفارش'];
 const groups=[[0],[1,2],[3],[4,5]];
 const nav=document.createElement('div');nav.className='studio-steps';nav.setAttribute('aria-label','مراحل طراحی پرده');
 const progress=document.createElement('div');progress.className='studio-progress';progress.innerHTML='<span></span>';
 const host=document.createElement('div');host.className='studio-wizard';
 const panels=groups.map((indices,i)=>{
  const p=document.createElement('div');p.className='studio-step-panel'+(i===0?' active':'');p.dataset.step=String(i);
  indices.forEach(index=>{if(sections[index])p.appendChild(sections[index])});
  const controls=document.createElement('div');controls.className='studio-nav';
  const back=document.createElement('button');back.type='button';back.textContent='مرحله قبل';back.className='';back.hidden=i===0;
  const next=document.createElement('button');next.type='button';next.textContent=i===3?'بازگشت به مرحله اول':'مرحله بعد';next.className='primary';
  back.addEventListener('click',()=>show(i-1));next.addEventListener('click',()=>show(i===3?0:i+1));
  controls.append(back,next);p.appendChild(controls);host.appendChild(p);return p;
 });
 const actions=panel.querySelector('.actions'),note=actions?.nextElementSibling;
 panel.insertBefore(nav,sections[0]);panel.insertBefore(progress,sections[0]);
 panel.insertBefore(host,sections[0]);
 if(actions){host.appendChild(actions);if(note)host.appendChild(note)}
 labels.forEach((label,i)=>{const b=document.createElement('button');b.type='button';b.className='studio-step'+(i===0?' active':'');b.innerHTML='<span class="num">'+(i+1)+'</span><span>'+label+'</span>';b.addEventListener('click',()=>show(i));nav.appendChild(b)});
 let current=0;
 function show(i){current=Math.max(0,Math.min(3,i));panels.forEach((p,n)=>p.classList.toggle('active',n===current));[...nav.children].forEach((b,n)=>{b.classList.toggle('active',n===current);b.classList.toggle('done',n<current)});progress.firstElementChild.style.width=((current+1)*25)+'%';if(innerWidth<900)panel.scrollIntoView({behavior:'smooth',block:'start'})}
 show(0);
 // Keep visual cards and dropdowns synchronized, including visibility toggles.
 document.querySelectorAll('[data-layer]').forEach(btn=>{btn.addEventListener('click',()=>{const id=btn.dataset.layer;const toggle={lining:'showLining',sheer:'showSheer',sideValance:'showSide',cornice:'showCornice'}[id];if(toggle){const el=document.getElementById(toggle);if(el)el.checked=true}})});
 // Add a clear fabric-quality cue without pretending these are real inventory samples.
 const colorBlock=document.getElementById('colors');
 if(colorBlock){const chip=document.createElement('div');chip.className='fabric-chip';chip.innerHTML='<span class="texture"></span><span><strong>نمونه بافت پارچه</strong><small>نمایش بافت شبیه‌سازی‌شده؛ انتخاب پارچه واقعی در فروشگاه</small></span>';colorBlock.after(chip)}
 // Avoid selecting non-active layer values while a layer is hidden.
 [['showLining','lining'],['showSheer','sheer'],['showSide','sideValance'],['showCornice','cornice']].forEach(([toggle,id])=>{
  const el=document.getElementById(toggle),sel=document.getElementById(id);if(!el||!sel)return;
  el.addEventListener('change',()=>{if(!el.checked){sel.value='none';sel.dispatchEvent(new Event('change',{bubbles:true}))}});
 });
 // Helpful measurement installation options, retained in the order summary.
 const settings=sections[4];
 if(settings){const extra=document.createElement('div');extra.className='section';extra.innerHTML='<h2>نوع نصب و یراق</h2><label class="field-label" for="mountType">محل نصب</label><select id="mountType"><option>سقف</option><option>دیواری</option><option>داخل قاب پنجره</option></select><label class="field-label" for="hardwareType">نوع یراق</label><select id="hardwareType"><option>ریل سقفی</option><option>ریل مخفی</option><option>میله پرده</option><option>ریل برقی (درخواست مشاوره)</option></select><label class="field-label" for="dropType">قد پرده</label><select id="dropType"><option>تا روی زمین</option><option>۱ تا ۲ سانتی‌متر بالاتر از زمین</option><option>لب پنجره</option><option>سفارشی</option></select>';settings.appendChild(extra)}
 // Include the full specification in the WhatsApp handoff.
 const order=document.getElementById('orderBtn');
 if(order)order.onclick=()=>{
  const val=id=>document.getElementById(id)?.selectedOptions?.[0]?.text||'—';
  const text=['درخواست طراحی پرده بامدار','مدل: '+val('model'),'رنگ پارچه: '+(document.querySelector('[data-color][aria-pressed="true"]')?.getAttribute('aria-label')||'انتخاب نشده'),'آستر: '+val('lining'),'حریر: '+val('sheer'),'کناره و والان: '+val('sideValance'),'کتیبه: '+val('cornice'),'دکور: '+val('decor'),'عرض: '+document.getElementById('width')?.value+' متر','ارتفاع: '+document.getElementById('height')?.value+' متر','مساحت: '+(document.getElementById('area')?.textContent||''),'محل نصب: '+val('mountType'),'یراق: '+val('hardwareType'),'قد پرده: '+val('dropType'),'لطفاً برای بررسی طرح و اعلام قیمت راهنمایی کنید.'].join(String.fromCharCode(10))
  window.open('https://wa.me/?text='+encodeURIComponent(text),'_blank','noopener');
 };
})();