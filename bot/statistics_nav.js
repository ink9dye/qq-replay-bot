(()=>{
  const nav=document.querySelector('body>.main-nav');
  if(!nav)return;
  const marker=location.pathname.indexOf('/statistics');
  const prefix=marker<0?'':location.pathname.slice(0,marker);
  const p=marker<0?'/statistics':location.pathname.slice(marker);
  const links=[['/statistics','玩家排名'],['/statistics/cards-report','卡片统计'],
    ['/statistics/cards-extra','额外卡'],['/statistics/matrix','卡组胜率'],
    ['/statistics/recordings','录像筛选'],['/statistics/deck-naming','卡组命名'],
    ['/statistics/devices','设备与观战'],['/statistics/small-world','小世界']];
  let active;
  if(p.includes('/small-world'))active='/statistics/small-world';
  else if(p.includes('/devices'))active='/statistics/devices';
  else if(p.includes('deck-naming'))active='/statistics/deck-naming';
  else if(p.includes('cards-extra'))active='/statistics/cards-extra';
  else if(p.includes('card')||p.includes('investment'))active='/statistics/cards-report';
  else if(p.includes('matrix'))active='/statistics/matrix';
  else if(p.includes('recording'))active='/statistics/recordings';
  else active='/statistics';
  nav.setAttribute('aria-label','主要功能');
  nav.replaceChildren(...links.map(([href,label])=>{
    const a=document.createElement('a');a.href=prefix+href;a.textContent=label;
    if(href===active)a.setAttribute('aria-current','page');
    if(href==='/statistics/small-world')a.dataset.smallWorld='1';
    return a;
  }));

  if(!document.documentElement.classList.contains('web-ui'))return;
  const selected=nav.querySelector('[aria-current=page]');
  const label=document.createElement('span');
  label.className='mobile-nav-name';
  label.textContent=selected.textContent;
  const trigger=document.createElement('button');
  trigger.className='mobile-nav-trigger';
  trigger.type='button';
  trigger.textContent='☰';
  trigger.setAttribute('aria-label','打开菜单');
  trigger.setAttribute('aria-haspopup','dialog');
  trigger.setAttribute('aria-controls','mobile-nav');
  trigger.setAttribute('aria-expanded','false');
  nav.prepend(label,trigger);
  const menu=document.createElement('dialog');
  menu.id='mobile-nav';
  menu.className='nav-menu';
  menu.setAttribute('aria-label','主要功能');
  const close=document.createElement('button');
  close.className='mobile-nav-close';
  close.type='button';
  close.textContent='✕';
  close.setAttribute('aria-label','关闭菜单');
  const menuLinks=Array.from(nav.querySelectorAll('a'),link=>link.cloneNode(true));
  const bar=document.createElement('div');
  bar.className='menu-bar';
  const title=document.createElement('strong');
  title.textContent='菜单';
  bar.append(title,close);
  menu.append(bar,...menuLinks);
  document.body.append(menu);
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  const mobile=matchMedia('(max-width:520px)');
  function finish(){
    if(!menu.open)return;
    menu.close();
    menu.classList.remove('is-closing');
    trigger.setAttribute('aria-expanded','false');
    if(mobile.matches)trigger.focus({preventScroll:true});
  }
  function dismiss(){
    if(reduce.matches){finish();return;}
    if(menu.classList.contains('is-closing'))return;
    menu.classList.add('is-closing');
    setTimeout(finish,200);
  }
  trigger.addEventListener('click',()=>{
    menu.showModal();
    trigger.setAttribute('aria-expanded','true');
    menuLinks[0].focus({preventScroll:true});
  });
  close.addEventListener('click',dismiss);
  menu.addEventListener('cancel',event=>{event.preventDefault();dismiss();});
  menu.addEventListener('click',event=>{if(event.target.closest('a'))finish();});
  mobile.addEventListener('change',()=>{if(!mobile.matches)finish();});

})();
