/* BAMDAR — independent front-valance and side-panel model library */
(()=> {
 const panel=document.querySelector('.panel');if(!panel)return;
 const host=document.getElementById('sideValance')?.closest('.section')
  || [...panel.querySelectorAll('.section')].find(s=>[...s.querySelectorAll('h2')].some(h=>h.textContent.includes('انتخاب تصویری اجزای پرده')))
  || panel;
 if(host.querySelector('.studio-reference-catalog'))return;
 const root=document.createElement('section');root.className='studio-reference-catalog';
 root.innerHTML='<h2 class="studio-catalog-heading">کتابخانه تخصصی مدل‌های دکور</h2><p class="studio-catalog-intro">مدل والان جلویی و کناره‌های پرده مستقل‌اند؛ هرکدام را جداگانه روشن، انتخاب یا حذف کنید. پیش‌نمایش سه‌بعدی با انتخاب هر مدل به‌روزرسانی می‌شود.</p><details class="studio-accordion" open><summary>والان و دکور جلوی پنجره</summary><div class="studio-accordion-body"><label class="studio-visibility"><input type="checkbox" data-visibility="front" checked> نمایش والان جلو</label><div class="studio-catalog-tools"><button type="button" class="studio-delete" data-clear="front">حذف والان جلو</button></div><div class="studio-catalog-grid" data-grid="front"></div></div></details><details class="studio-accordion" open><summary>کناره‌های تزئینی دو طرف پرده</summary><div class="studio-accordion-body"><label class="studio-visibility"><input type="checkbox" data-visibility="side" checked> نمایش کناره‌ها</label><div class="studio-catalog-tools"><button type="button" class="studio-delete" data-clear="side">حذف کناره‌ها</button></div><div class="studio-catalog-grid" data-grid="side"></div></div></details>';
 host.appendChild(root);
 const frontNames=['والان نرم یک‌تکه','والان دو قوس کلاسیک','سه قوس دالبری','چهار قوس ظریف','والان عمیق یک‌تکه','والان عمیق دو‌بخشی','والان چندلایه سه‌قوس','والان چندلایه چهارقوس','والان دم‌دار نامتقارن','والان دم‌دار دو‌بخشی','والان سلطنتی سه‌قوس','والان سلطنتی پرکار','تاج‌دار چندلایه','تاج بلند شاخص'];
 const sideNames=['کناره ساده چین‌دار','کناره جمع‌شونده با گره','کناره پهن کلاسیک','کناره باریک مدرن','کناره ریشه‌دار','کناره حاشیه‌دار','کناره با آویز بلند','کناره با آویز کوتاه','کناره منگوله‌دار','کناره منگوله‌دار متراکم','کناره تزئینی چندردیفه','کناره سلطنتی','کناره تاج‌دار','کناره مجلل برجسته'];
 const state=window.BamdarDecorSelection=Object.assign({front:0,side:0,showFront:true,showSide:true},window.BamdarDecorSelection||{});
 function art(kind,i){
  const n=i+1,drop=kind==='front'?14+(i%7)*4:20+(i%5)*3,seg=kind==='front'?1+i%4:2+i%3;
  let path='';
  for(let k=0;k<seg;k++){let x=8+k*84/seg,w=84/seg;path+=kind==='front'?'<path d="M '+x+' 18 Q '+(x+w/2)+' '+(18+drop)+' '+(x+w)+' 18" />':'<path d="M '+(x+5)+' 12 Q '+(x+w/2)+' 28 '+(x+w-5)+' 12 L '+(x+w-5)+' 91 Q '+(x+w/2)+' '+(91-drop/2)+' '+(x+5)+' 91 Z" />'}
  return '<svg viewBox="0 0 100 100" role="img" aria-label="طرح '+n+'"><path class="art-rod" d="M5 15H95"/><g class="art-cloth">'+path+'</g><path class="art-trim" d="M8 20H92"/><circle cx="5" cy="15" r="3"/><circle cx="95" cy="15" r="3"/></svg>';
 }
 function fire(){window.dispatchEvent(new Event('bamdar-decor-change'))}
 function choose(kind,index){
  state[kind]=index;
  const select=document.getElementById(kind==='front'?'decor':'sideValance');
  if(select){const vals=kind==='front'?['plain','scallop','swag','tassel']:['classic','royal','modern','side'];select.value=kind==='front'?vals[index%4]:vals[index%4];select.dispatchEvent(new Event('change',{bubbles:true}))}
  root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  fire();
 }
 ['front','side'].forEach(kind=>{
  const grid=root.querySelector('[data-grid="'+kind+'"]'),names=kind==='front'?frontNames:sideNames;
  names.forEach((name,i)=>{
   const b=document.createElement('button');b.type='button';b.className='studio-model-card';b.dataset.kind=kind;b.dataset.model=kind+'-'+String(i+1).padStart(2,'0');b.setAttribute('aria-pressed',String(i===0));
   b.innerHTML='<span class="studio-model-art">'+art(kind,i)+'</span><b>'+name+'</b><small>کد '+String(i+1).padStart(2,'0')+'</small>';
   b.addEventListener('click',()=>choose(kind,i));grid.appendChild(b);
  });
 });
 root.querySelectorAll('[data-visibility]').forEach(input=>input.addEventListener('change',()=>{
  const kind=input.dataset.visibility;state[kind==='front'?'showFront':'showSide']=input.checked;fire();
 }));
 root.querySelectorAll('[data-clear]').forEach(button=>button.addEventListener('click',()=>{
  const kind=button.dataset.clear;state[kind]=-1;
  const select=document.getElementById(kind==='front'?'decor':'sideValance');
  if(select){select.value=kind==='front'?'plain':'none';select.dispatchEvent(new Event('change',{bubbles:true}))}
  root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach(b=>b.setAttribute('aria-pressed','false'));
  fire();
 }));
 const initial=(kind)=>{const idx=state[kind];if(Number.isInteger(idx)&&idx>=0)root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===idx)))};
 initial('front');initial('side');
})();