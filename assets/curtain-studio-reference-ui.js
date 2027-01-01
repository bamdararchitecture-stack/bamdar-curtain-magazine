/* BAMDAR — mobile visual selectors; all controls stay synchronized with the 2D renderer. */
(()=> {
 const panel=document.querySelector('.panel'); if(!panel)return;
 const specs=[
  ['model','مدل اصلی پرده','فرم و حالت آویز پرده'],
  ['lining','آستر','لایه پشتی و میزان پوشانندگی'],
  ['sheer','حریر و تور','لایه سبک جلوی پنجره'],
  ['sideValance','کناره‌های پرده','فرم و آرایش دو طرف پنجره'],
  ['cornice','کتیبه','پوشش بالای پنجره'],
  ['decor','مدل دکور والان','فرم لبه و تزئینات والان']
 ];
 const colorNames={'#e8dfcf':'کرم','#b9a995':'بژ','#7c8992':'طوسی','#344b61':'آبی نفتی','#7d5d50':'قهوه‌ای','#879078':'سبز زیتونی','#c9a4a0':'صورتی چرک','#f7f4ed':'سفید'};
 const descriptions={
  model:{wave:'چین‌های نرم و پیوسته',pleat:'چین منظم و کلاسیک',punch:'حلقه‌های پانچ',roman:'جمع‌شونده افقی',zebra:'نوارهای متناوب',shade:'سطح یکپارچه'},
  lining:{none:'بدون لایه پشتی',white:'پوشش روشن',ivory:'رنگ گرم و ملایم',gray:'رنگ خنثی',blackout:'پوشانندگی بیشتر'},
  sheer:{none:'بدون حریر',white:'سبک و روشن',ivory:'لطیف و گرم',gray:'خنثی و مدرن',linen:'بافت طبیعی'},
  sideValance:{none:'حذف کناره‌ها',classic:'فرم کلاسیک',royal:'فرم پرکار',modern:'خطوط ساده',side:'فقط دو کناره'},
  cornice:{none:'بدون کتیبه',simple:'فرم مینیمال',upholstered:'پوشش پارچه‌ای',wood:'ظاهر چوبی'},
  decor:{plain:'ساده و مینیمال',scallop:'لبه هلالی',swag:'دراپه‌ای و منحنی',tassel:'تزئین منگوله‌ای'}
 };
 const toggles={lining:'showLining',sheer:'showSheer',sideValance:'showSide',cornice:'showCornice'};
 function makePicker(id,title,desc){
  const select=document.getElementById(id);if(!select||select.dataset.visualPicker==='1')return;
  select.dataset.visualPicker='1';
  const picker=document.createElement('div');picker.className='reference-picker';picker.setAttribute('aria-label',title+'؛ انتخاب تصویری');
  [...select.options].forEach(opt=>{
   const b=document.createElement('button');b.type='button';b.className='reference-choice';b.dataset.value=opt.value;
   b.setAttribute('aria-pressed',String(select.value===opt.value));
   const sample=document.createElement('span');sample.className='sample sample-'+id+'-'+opt.value.replace(/[^a-z0-9]/gi,'');
   sample.setAttribute('aria-hidden','true');
   const copy=document.createElement('span'),name=document.createElement('b'),detail=document.createElement('small');
   name.textContent=opt.text;detail.textContent=descriptions[id]?.[opt.value]||(opt.value==='none'?'حذف این لایه':desc);
   copy.append(name,detail);b.append(sample,copy);
   b.addEventListener('click',()=>{
    select.value=opt.value;select.dispatchEvent(new Event('change',{bubbles:true}));
    picker.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    const toggle=toggles[id];if(toggle){const el=document.getElementById(toggle);if(el){el.checked=opt.value!=='none';el.dispatchEvent(new Event('change',{bubbles:true}));}}
   });
   picker.appendChild(b);
  });
  select.after(picker);
  select.addEventListener('change',()=>picker.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===select.value))));
 }
 specs.forEach(([id,title,desc])=>makePicker(id,title,desc));
 const colorHost=document.getElementById('colors');
 if(colorHost&&!colorHost.dataset.visualPicker){
  colorHost.dataset.visualPicker='1';
  const grid=document.createElement('div');grid.className='reference-color-grid';
  colorHost.querySelectorAll('[data-color]').forEach(old=>{
   const value=old.dataset.color,label=old.getAttribute('aria-label')||colorNames[value]||'رنگ پارچه';
   const b=document.createElement('button');b.type='button';b.className='reference-color';b.setAttribute('aria-pressed',String(old.getAttribute('aria-pressed')==='true'));
   const swatch=document.createElement('i');swatch.style.background=value;const name=document.createElement('b');name.textContent=label;b.append(swatch,name);
   b.addEventListener('click',()=>{old.click();grid.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))});
   grid.appendChild(b);
  });
  colorHost.after(grid);
 }
 document.getElementById('status')?.setAttribute('aria-live','polite');
 const output=document.getElementById('curtainOutput');
 if(output){const heading=output.querySelector('.preview-head strong');if(heading)heading.textContent='پیش‌نمایش زنده طراحی شما';}
 const intro=document.querySelector('.intro p');
 if(intro)intro.textContent='هر بخش را جداگانه انتخاب کنید؛ تغییر مدل، رنگ و اجزای پرده بلافاصله در پیش‌نمایش دوبعدی اعمال می‌شود.';
})();