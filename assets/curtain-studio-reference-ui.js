/* Reference-inspired card controls for BAMDAR Curtain Studio */
(()=> {
 const panel=document.querySelector('.panel'); if(!panel)return;
 const specs=[
  ['model','مدل پرده','انتخاب فرم اصلی پرده'],
  ['lining','آستر','لایه پشتی و میزان پوشانندگی'],
  ['sheer','حریر و تور','لایه سبک جلوی پنجره'],
  ['sideValance','کناره و والان','ترکیب تزئینی اطراف پنجره'],
  ['cornice','کتیبه','پوشش بالای پنجره'],
  ['decor','مدل دکور کناره و والان','فرم لبه و تزئینات']
 ];
 const colorNames={'#e8dfcf':'کرم','#b9a995':'بژ','#7c8992':'طوسی','#344b61':'آبی نفتی','#7d5d50':'قهوه‌ای','#879078':'سبز زیتونی','#c9a4a0':'صورتی چرک','#f7f4ed':'سفید'};
 const sampleFor=(id,value)=>{
  if(id==='model')return ({wave:'موج‌دار',pleat:'پلیسه',punch:'پانچ',roman:'رومن',zebra:'زبرا',shade:'شید'})[value]||'مدل پرده';
  if(id==='lining')return ({none:'بدون آستر',white:'آستر سفید',ivory:'آستر شیری',gray:'آستر طوسی',blackout:'بلک‌اوت'})[value]||'آستر';
  if(id==='sheer')return ({none:'بدون حریر',white:'حریر سفید',ivory:'حریر شیری',gray:'حریر طوسی روشن',linen:'حریر بافت‌دار'})[value]||'حریر';
  if(id==='sideValance')return ({none:'بدون دکور',classic:'کلاسیک دراپه‌ای',royal:'سلطنتی',modern:'مدرن صاف',side:'فقط دو کناره'})[value]||'دکور';
  if(id==='cornice')return ({none:'بدون کتیبه',simple:'کتیبه ساده',upholstered:'کتیبه پارچه‌ای',wood:'کتیبه طرح چوب'})[value]||'کتیبه';
  return ({plain:'ساده و مینیمال',scallop:'لبه هلالی',swag:'دکور دراپه‌ای',tassel:'منگوله‌دار'})[value]||'مدل دکور';
 };
 specs.forEach(([id,title,desc])=>{
  const select=document.getElementById(id); if(!select||select.dataset.referenceReady)return;
  select.dataset.referenceReady='1';
  const picker=document.createElement('div');picker.className='reference-picker';picker.setAttribute('aria-label',title+'؛ انتخاب تصویری');
  [...select.options].forEach((opt,index)=>{
   const b=document.createElement('button');b.type='button';b.className='reference-choice';b.dataset.value=opt.value;
   b.setAttribute('aria-pressed',String(select.value===opt.value));
   b.innerHTML='<span class="sample" aria-hidden="true"></span><span><b>'+sampleFor(id,opt.value)+'</b><small>'+(opt.value==='none'?'حذف این لایه':desc)+'</small></span>';
   b.addEventListener('click',()=>{
    select.value=opt.value;select.dispatchEvent(new Event('change',{bubbles:true}));
    picker.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    const toggle={lining:'showLining',sheer:'showSheer',sideValance:'showSide',cornice:'showCornice'}[id];
    if(toggle){const el=document.getElementById(toggle);if(el){el.checked=opt.value!=='none';el.dispatchEvent(new Event('change',{bubbles:true}));}}
   });
   picker.appendChild(b);
  });
  select.after(picker);
  select.addEventListener('change',()=>picker.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===select.value))));
 });
 const colorHost=document.getElementById('colors');
 if(colorHost&&!colorHost.dataset.referenceReady){
  colorHost.dataset.referenceReady='1';
  const grid=document.createElement('div');grid.className='reference-color-grid';
  colorHost.querySelectorAll('[data-color]').forEach(old=>{
   const value=old.dataset.color,label=old.getAttribute('aria-label')||colorNames[value]||'رنگ پارچه';
   const b=document.createElement('button');b.type='button';b.className='reference-color';b.setAttribute('aria-pressed',String(old.getAttribute('aria-pressed')==='true'));
   b.innerHTML='<i style="background:'+value+'"></i><b>'+label+'</b>';
   b.addEventListener('click',()=>{old.click();grid.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))});
   grid.appendChild(b);
  });
  colorHost.after(grid);
 }
 // Keep the preview as the first, always-visible workspace; keep the full catalogue below it.
 document.querySelectorAll('.studio-step-panel').forEach(p=>p.classList.add('reference-visible'));
 document.getElementById('status')?.setAttribute('aria-live','polite');
 const output=document.getElementById('curtainOutput');
 if(output){const heading=output.querySelector('.preview-head strong');if(heading)heading.textContent='پیش‌نمایش زنده طراحی شما';}
 const intro=document.querySelector('.intro p');
 if(intro)intro.textContent='مدل، رنگ و اجزای پرده را از کارت‌های تصویری انتخاب کنید؛ نتیجه هر انتخاب بلافاصله در پنجره پیش‌نمایش نمایش داده می‌شود.';
})();
