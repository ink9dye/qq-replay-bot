window.FilterControls={
 values(id){const s=document.getElementById(id);return s.dataset.none==='1'?['"__no_selection__"']:Array.from(s.selectedOptions).map(o=>o.value).filter(Boolean)},
 enhance(ids,changed){for(const id of ids){const s=document.getElementById(id);s.multiple=true;s.size=4;const tools=document.createElement('div'),summary=document.createElement('small');tools.style.cssText='display:flex;gap:6px;flex-wrap:wrap;margin:6px 0';summary.style.display='block';const update=()=>{const values=Array.from(s.selectedOptions).filter(o=>o.value);summary.textContent=values.length?'已选：'+values.map(o=>o.textContent).join('、'):'不限制';};{const b=document.createElement('button');b.type='button';b.textContent='清空';b.dataset.uiButton='ui-text';b.className='secondary';b.onclick=()=>{for(const o of s.options)o.selected=false;s.dataset.none='0';update();changed()};tools.append(b)}s.after(tools,summary);s.addEventListener('change',()=>{s.dataset.none='0';update()});update()}}
};

// Card choices toggle independently on a plain click; no Ctrl/Command required.
// allowedParts() 返回当前模式允许的构筑分区：抽到/未抽到只对主卡组有意义，所以额外与Side不提供选择。
FilterControls.cardPicker=function(id,searchId,allowedParts){
 const select=document.getElementById(id),search=document.getElementById(searchId);
 select.multiple=true;select.hidden=true;select.style.setProperty('display','none','important');
 const chips=document.createElement('div'),tools=document.createElement('div'),hint=document.createElement('small');
 chips.className='card-chips'+(id.includes('not_card')?' exclude-chips':'');chips.setAttribute('aria-label','已选卡片');
 chips.style.cssText='display:flex;flex-wrap:wrap;gap:4px;margin:8px 0';
 let candidates;
 const update=()=>{
  const selected=Array.from(select.selectedOptions);
  chips.replaceChildren();
  for(const option of selected){const chip=document.createElement('span'),remove=document.createElement('button');chip.className='chip';chip.append(document.createTextNode(option.textContent+' '));remove.type='button';remove.textContent='×';remove.setAttribute('aria-label','移除'+option.textContent);remove.onclick=()=>{option.selected=false;update()};chip.append(remove);chips.append(chip)}
  hint.textContent=selected.length?'已选'+selected.length+'张卡；点击×移除':'不限制卡片';
  if(candidates)candidates.render();
 };
 {const button=document.createElement('button');button.type='button';button.textContent='清空';button.dataset.uiButton='ui-text';button.className='secondary';button.onclick=()=>{for(const o of select.options)o.selected=false;update()};tools.append(button)}
 select.after(chips,tools,hint);
 candidates=window.StatisticsAutocomplete.attach(search,{
  label:'卡片候选',
  items:()=>{const parts=allowedParts?allowedParts():null;return Array.from(select.options)
   .filter(o=>!o.selected&&(!parts||parts.includes(o.dataset.part||'main')))
   .map(o=>({value:o.value,label:o.textContent.replace(/\s+#\d+$/,''),detail:o.value,option:o}))},
  choose:item=>{item.option.selected=true;search.value='';update()}
 });
 select.addEventListener('change',update);update();return update;
};

FilterControls.rateBar=function(cell, value){
 const rate = Number(value);
 if(value == null || !Number.isFinite(rate))return;
 const edges=[35,42,47,53,58,65];
 const colors=['#a8321a','#d9663e','#f4b79a','#f3f1ea','#a9d6ba','#4f9a6e','#17533a'];
 const first=edges.findIndex(edge=>rate<=edge);
 cell.classList.add('rate-underline');
 cell.style.setProperty('--rate-width',Math.max(0,Math.min(100,rate))+'%');
 cell.style.setProperty('--rate-color',colors[first<0?6:first]);
};
FilterControls.segments=function(select){
 select.multiple=true;
 select.hidden=true;
 const controls=document.createElement('div');
 controls.className='outcome-segments';controls.setAttribute('role','group');controls.setAttribute('aria-label','胜负');
 const buttons=[...select.options].filter(option=>option.value).map(option=>{
  const button=document.createElement('button');button.type='button';button.textContent=option.textContent;
  button.onclick=()=>{option.selected=!option.selected;select.dispatchEvent(new Event('change'))};
  controls.append(button);return [option,button];
 });
 const sync=()=>{for(const [option,button] of buttons)button.setAttribute('aria-pressed',String(option.selected))};
 select.after(controls);select.addEventListener('change',sync);sync();
};
FilterControls.summary=function(filters,describe){
 const summary=document.createElement('div');summary.className='filter-summary';summary.hidden=true;
 const label=document.createElement('span');
 const edit=document.createElement('button');edit.type='button';edit.textContent='修改';edit.dataset.uiButton='ui-text';
 edit.onclick=()=>{summary.hidden=true;filters.hidden=false;filters.querySelector('input:not([type=hidden]),select,button')?.focus()};
 summary.append(label,edit);filters.before(summary);
 return ()=>{label.textContent=describe();filters.hidden=true;summary.hidden=false};
};

// 与录像筛选一致：快捷区间按北京时间自然日，开始含、结束不含；自定义为空表示全部时间。
FilterControls.bindDateRange=function(onChange){
 const buttons=[...document.querySelectorAll('[data-days]')];
 const custom=document.getElementById('customDates');
 const start=document.getElementById('start'),end=document.getElementById('end');
 if(!buttons.length||!custom||!start||!end)return null;
 const notify=()=>{if(typeof onChange==='function')onChange()};
 const customButton=buttons.find(button=>button.dataset.days==='custom')||buttons[buttons.length-1];
 const select=button=>{for(const item of buttons)item.setAttribute('aria-pressed',String(item===button));custom.hidden=button.dataset.days!=='custom'};
 for(const button of buttons)button.onclick=()=>{
  select(button);
  if(button.dataset.days==='custom'){notify();return;}
  const today=new Date(new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Shanghai'})+'T00:00:00+08:00');
  const dateAt=offset=>new Date(today.getTime()+offset*86400000+28800000).toISOString().slice(0,16);
  start.value=dateAt(1-Math.max(1,Number(button.dataset.days)));
  end.value=dateAt(1);
  notify();
 };
 start.addEventListener('change',notify);
 end.addEventListener('change',notify);
 select(customButton);
 const trim=value=>value?String(value).slice(0,16):'';
 return {
  params(query){
   if(start.value)query.set('start',start.value+':00+08:00');
   if(end.value)query.set('end',end.value+':00+08:00');
   return query;
  },
  hasRange(){return Boolean(start.value||end.value)},
  clear(){start.value='';end.value='';select(customButton);notify();},
  restore(from,to){start.value=trim(from);end.value=trim(to);select(customButton);notify();},
 };
};
