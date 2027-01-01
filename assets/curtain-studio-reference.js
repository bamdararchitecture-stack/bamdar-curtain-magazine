/* BAMDAR — independent front-valance and side-panel model library */
(()=> {
 const panel=document.querySelector('.panel');if(!panel)return;
 const host=document.getElementById('sideValance')?.closest('.section')
  || [...panel.querySelectorAll('.section')].find(s=>[...s.querySelectorAll('h2')].some(h=>h.textContent.includes('انتخاب تصویری اجزای پرده')))
  || panel;
 if(host.querySelector('.studio-reference-catalog'))return;
 const root=document.createElement('section');root.className='studio-reference-catalog';
 root.innerHTML='<h2 class="studio-catalog-heading">کتابخانه تخصصی مدل‌های دکور</h2><p class="studio-catalog-intro">مدل والان جلویی و کناره‌های پرده مستقل‌اند؛ هرکدام را جداگانه روشن، انتخاب یا حذف کنید. پیش‌نمایش دوبعدی سبک با انتخاب هر مدل به‌روزرسانی می‌شود.</p><details class="studio-accordion"><summary>والان و دکور جلوی پنجره</summary><div class="studio-accordion-body"><label class="studio-visibility"><input type="checkbox" data-visibility="front" checked> نمایش والان جلو</label><div class="studio-catalog-tools"><button type="button" class="studio-delete" data-clear="front">حذف والان جلو</button></div><div class="studio-catalog-grid" data-grid="front"></div></div></details><details class="studio-accordion"><summary>کناره‌های تزئینی دو طرف پرده</summary><div class="studio-accordion-body"><label class="studio-visibility"><input type="checkbox" data-visibility="side" checked> نمایش کناره‌ها</label><div class="studio-catalog-tools"><button type="button" class="studio-delete" data-clear="side">حذف کناره‌ها</button></div><div class="studio-catalog-grid" data-grid="side"></div></div></details>';
 host.appendChild(root);
 const style=document.createElement('style');style.textContent='.studio-reference-catalog{margin-top:18px;padding:14px;border:1px solid #e7dfd2;border-radius:15px;background:#fbfaf7}.studio-catalog-heading{font-size:17px;margin:0 0 8px}.studio-catalog-intro{font-size:12px;line-height:1.9;color:#68737c;margin:0 0 14px}.studio-accordion{border:1px solid #e7dfd2;border-radius:12px;background:#fff;margin:10px 0;overflow:hidden}.studio-accordion>summary{cursor:pointer;padding:13px 14px;font-weight:700;color:#253646}.studio-accordion-body{padding:10px}.studio-visibility{display:flex;align-items:center;gap:8px;font-size:13px;margin:4px 0 10px}.studio-catalog-tools{display:flex;justify-content:flex-end;margin:6px 0}.studio-delete{border:1px solid #b66d61;background:#fff8f6;color:#914c42;border-radius:9px;padding:8px 12px}.studio-catalog-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.studio-model-card{display:flex;min-width:0;flex-direction:column;align-items:stretch;gap:5px;text-align:center;border:1px solid #e3ddd2;border-radius:10px;background:#fff;padding:7px;color:#263746}.studio-model-card[aria-pressed=true]{border:2px solid #b58a43;background:#fbf6eb;padding:6px}.studio-model-art{display:block;height:82px;background:linear-gradient(#eee9df,#f8f5ef);border-radius:7px;overflow:hidden}.studio-model-art svg{width:100%;height:100%}.studio-model-art .art-rod{stroke:#8f7046;stroke-width:3;fill:none}.studio-model-art .art-cloth{fill:#d7c7ad;stroke:#8b7658;stroke-width:1.6}.studio-model-art .art-trim{stroke:#b28a4e;stroke-width:2;fill:none}.studio-model-art circle{fill:#b28a4e}.studio-model-card b{font-size:11px;line-height:1.6}.studio-model-card small{font-size:10px;color:#8b8174}@media(max-width:430px){.studio-catalog-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.studio-model-art{height:74px}}';
 document.head.appendChild(style);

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
  // Keep the full 14-option catalogue independent from the legacy four-value selects.
  // The 2D renderer reads these exact indices, so each card produces its own shape.
  state[kind]=index;
  const select=document.getElementById(kind==='front'?'decor':'sideValance');
  if(select){
   select.value=kind==='front'?(index===8||index===9?'tassel':index>=10?'swag':index%2?'scallop':'plain'):'classic';
   select.dispatchEvent(new Event('change',{bubbles:true}));
  }
  root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  fire();
 }
 function populate(kind){
  const grid=root.querySelector('[data-grid="'+kind+'"]');if(grid.dataset.loaded==='1')return;
  const names=kind==='front'?frontNames:sideNames;
  const fragment=document.createDocumentFragment();
  names.forEach((name,i)=>{
   const b=document.createElement('button');b.type='button';b.className='studio-model-card';b.dataset.kind=kind;b.dataset.model=kind+'-'+String(i+1).padStart(2,'0');b.setAttribute('aria-pressed',String(i===0));
   b.innerHTML='<span class="studio-model-art">'+art(kind,i)+'</span><b>'+name+'</b><small>کد '+String(i+1).padStart(2,'0')+'</small>';
   b.addEventListener('click',()=>choose(kind,i));fragment.appendChild(b);
  });
  grid.appendChild(fragment);grid.dataset.loaded='1';initial(kind);
 }
 root.querySelectorAll('.studio-accordion').forEach(details=>{
  const kind=details.querySelector('[data-grid]')?.dataset.grid;
  details.addEventListener('toggle',()=>{if(details.open&&kind)populate(kind)});
 });
 root.querySelectorAll('[data-visibility]').forEach(input=>{const kind=input.dataset.visibility;input.checked=kind==='front'?state.showFront!==false:state.showSide!==false;input.addEventListener('change',()=>{state[kind==='front'?'showFront':'showSide']=input.checked;fire()})});
 root.querySelectorAll('[data-clear]').forEach(button=>button.addEventListener('click',()=>{
  const kind=button.dataset.clear;state[kind]=-1;
  const select=document.getElementById(kind==='front'?'decor':'sideValance');
  if(select){select.value=kind==='front'?'plain':'none';select.dispatchEvent(new Event('change',{bubbles:true}))}
  root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach(b=>b.setAttribute('aria-pressed','false'));
  fire();
 }));
 const initial=(kind)=>{const idx=state[kind];if(Number.isInteger(idx)&&idx>=0)root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===idx)))};
})();