/* BAMDAR — reference-style decor model catalog (14 choices per group) */
(()=>{
 const panel=document.querySelector('.panel');if(!panel)return;
 const sections=[...panel.querySelectorAll('.section')];
 const host=sections.find(s=>[...s.querySelectorAll('h2')].some(h=>h.textContent.includes('انتخاب تصویری اجزای پرده'))) || sections.find(s=>s.querySelector('[data-layer]'));
 if(!host)return;
 const root=document.createElement('div');root.className='studio-reference-catalog';
 root.innerHTML='<details class="studio-accordion" open><summary>انتخاب اشیاء تزئینی جلوی پنجره</summary><div class="studio-accordion-body"><div class="studio-catalog-tools"><button type="button" class="studio-delete" data-clear="front">حذف اشیاء</button></div><div class="studio-catalog-grid" data-grid="front"></div></div></details><details class="studio-accordion"><summary>انتخاب اشیاء تزئینی دو طرف</summary><div class="studio-accordion-body"><div class="studio-catalog-tools"><button type="button" class="studio-delete" data-clear="side">حذف اشیاء</button></div><div class="studio-catalog-grid" data-grid="side"></div></div></details>';
 host.appendChild(root);
 const front=['plain','scallop','swag','tassel'];const side=['classic','royal','modern','side'];
 const labels=['مدل ۱','مدل ۲','مدل ۳','مدل ۴','مدل ۵','مدل ۶','مدل ۷','مدل ۸','مدل ۹','مدل ۱۰','مدل ۱۱','مدل ۱۲','مدل ۱۳','مدل ۱۴'];
 const state={front:0,side:0};
 window.BamdarDecorSelection={front:0,side:0};
 function choose(kind,index){state[kind]=index;window.BamdarDecorSelection[kind]=index;const id=kind==='front'?'decor':'sideValance';const el=document.getElementById(id);if(el){el.value=kind==='front'?front[index%front.length]:side[index%side.length];el.dispatchEvent(new Event('change',{bubbles:true}));}
  root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
 }
 ['front','side'].forEach(kind=>{const grid=root.querySelector('[data-grid="'+kind+'"]');labels.forEach((label,i)=>{const b=document.createElement('button');b.type='button';b.className='studio-model-card';b.dataset.kind=kind;b.setAttribute('aria-pressed',String(i===0));b.innerHTML='<span class="studio-model-art" aria-hidden="true"></span><b>'+label+'</b>';b.addEventListener('click',()=>choose(kind,i));grid.appendChild(b)});});
 root.querySelectorAll('[data-clear]').forEach(b=>b.addEventListener('click',()=>{const kind=b.dataset.clear;const id=kind==='front'?'decor':'sideValance';const el=document.getElementById(id);if(el){el.value=kind==='front'?'plain':'none';el.dispatchEvent(new Event('change',{bubbles:true}));}state[kind]=-1;window.BamdarDecorSelection[kind]=-1;root.querySelectorAll('[data-grid="'+kind+'"] .studio-model-card').forEach(x=>x.setAttribute('aria-pressed','false'));}));
 // Use the existing selection as the initial active card.
 const d=document.getElementById('decor'),s=document.getElementById('sideValance');if(d){const i=front.indexOf(d.value);if(i>=0)choose('front',i)}if(s){const i=side.indexOf(s.value);if(i>=0)choose('side',i)}
})();
