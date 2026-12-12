/* Visible candidates shared by card and deck inputs; uses existing page data. */
(() => {
  'use strict';
  const attached = new WeakMap();
  function attach(input, options) {
    if (attached.has(input)) return attached.get(input);
    const wrap = document.createElement('span'), list = document.createElement('ul');
    wrap.className = 'statistics-candidate-wrap';
    list.className = 'statistics-candidates';
    list.id = input.id + '-candidates';
    list.setAttribute('role', 'listbox');
    list.setAttribute('aria-label', options.label || '输入候选');
    list.hidden = true;
    input.before(wrap); wrap.append(input, list);
    input.setAttribute('role', 'combobox');
    input.setAttribute('aria-autocomplete', 'list');
    input.setAttribute('aria-controls', list.id);
    input.setAttribute('aria-expanded', 'false');
    input.setAttribute('autocomplete', 'off');
    let visible = [], active = -1, composing = false;
    const close = () => {
      list.hidden = true;
      input.setAttribute('aria-expanded', 'false');
      input.removeAttribute('aria-activedescendant');
      active = -1;
    };
    function choose(index) {
      const item = visible[index];
      if (!item) return;
      if (options.choose) options.choose(item);
      else {
        input.value = item.value;
        input.dispatchEvent(new Event('input', {bubbles:true}));
        input.dispatchEvent(new Event('change', {bubbles:true}));
      }
      close(); input.focus(); close();
    }
    function highlight() {
      for (const [index, row] of [...list.children].entries()) {
        row.setAttribute('aria-selected', String(index === active));
      }
      if (active >= 0) {
        input.setAttribute('aria-activedescendant', list.id + '-' + active);
        list.children[active].scrollIntoView({block:'nearest'});
      }
    }
    function render() {
      if (document.activeElement !== input || composing) return;
      const term = input.value.trim().toLocaleLowerCase();
      visible = options.items().filter(item => !term ||
        (item.label + ' ' + item.value).toLocaleLowerCase().includes(term)).slice(0, 40);
      list.replaceChildren(); active = -1;
      for (const [index, item] of visible.entries()) {
        const row = document.createElement('li'), name = document.createElement('span');
        row.id = list.id + '-' + index;
        row.setAttribute('role', 'option'); row.setAttribute('aria-selected', 'false');
        name.textContent = item.label; row.append(name);
        if (item.detail) { const detail = document.createElement('small'); detail.textContent = item.detail; row.append(detail); }
        row.addEventListener('pointerdown', event => event.preventDefault());
        row.addEventListener('click', event => { event.preventDefault(); choose(index); });
        list.append(row);
      }
      if (!visible.length) {
        const row = document.createElement('li'); row.className = 'candidate-note';
        row.textContent = input.dataset.candidateError ||
          (input.dataset.candidateLoading === '1' ? '正在加载候选…' : '没有匹配的候选');
        list.append(row);
      }
      list.hidden = false; input.setAttribute('aria-expanded', 'true');
      input.removeAttribute('aria-activedescendant');
    }
    input.addEventListener('input', render);
    input.addEventListener('focus', render);
    input.addEventListener('blur', close);
    input.addEventListener('compositionstart', () => { composing = true; close(); });
    input.addEventListener('compositionend', () => { composing = false; render(); });
    input.addEventListener('keydown', event => {
      if (composing || event.isComposing) return;
      if (event.key === 'Escape') { close(); return; }
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault(); event.stopImmediatePropagation();
        if (list.hidden) render();
        if (!visible.length) return;
        active = event.key === 'ArrowDown' ? (active + 1) % visible.length :
          (active < 0 ? visible.length - 1 : (active - 1 + visible.length) % visible.length);
        highlight();
      } else if (event.key === 'Enter' && !list.hidden && visible.length) {
        if (options.freeText && active < 0) { close(); return; }
        event.preventDefault(); event.stopImmediatePropagation(); choose(active < 0 ? 0 : active);
      }
    }, true);
    const control = {render, close}; attached.set(input, control); return control;
  }
  function enhance() {
    for (const input of document.querySelectorAll('input[list], input[data-candidate-source]')) {
      if (attached.has(input)) continue;
      const source = document.getElementById(input.getAttribute('list') || input.dataset.candidateSource);
      if (!source) continue;
      const freeText = /deck/i.test(source.id);
      if (freeText) input.title = '可输入卡组名的一部分，匹配所有名称包含它的卡组；也可选择候选';
      const control = attach(input, {freeText, items: () => [...source.options].filter(o => o.value).map(o => ({
        value:o.value, label:o.label || o.textContent || o.value
      }))});
      input.removeAttribute('list');
      new MutationObserver(control.render).observe(source, {subtree:true, childList:true, attributes:true, characterData:true});
      new MutationObserver(control.render).observe(input, {attributes:true, attributeFilter:['data-candidate-loading','data-candidate-error']});
    }
  }
  function deckFilter(id, submit, options = {}) {
    const input = document.getElementById(id);
    const source = document.getElementById(input.getAttribute('list'));
    const tools = document.createElement('span');
    const confirm = document.createElement('button');
    const no60 = document.createElement('button');
    tools.className = 'statistics-deck-actions';
    confirm.type = no60.type = 'button';
    confirm.textContent = '确定';
    no60.title = '不统计 60 张主卡组';
    const excluded = () => no60.getAttribute('aria-pressed') === 'true';
    no60.textContent = '排除 60 卡组';
    const setExcluded = value => {
      no60.setAttribute('aria-pressed', String(value));
      if (options.onExclude) options.onExclude(value);
    };
    setExcluded(false);
    const control = attach(input, {
      label: '卡组候选',
      freeText: true,
      items: () => {
        const names = options.names ? options.names() : [...source.options].map(o => o.value);
        return names.filter(name => name && (!excluded() || !name.startsWith('60')))
          .map(name => ({value: name, label: name}));
      },
      choose: item => {
        input.value = item.value;
        if (options.choose) options.choose(item.value);
      }
    });
    input.removeAttribute('list');
    if (source) new MutationObserver(control.render).observe(source, {subtree:true, childList:true, attributes:true});
    new MutationObserver(control.render).observe(input, {
      attributes:true, attributeFilter:['data-candidate-loading','data-candidate-error']
    });
    input.parentElement.after(tools);
    tools.append(confirm, no60);
    const confirmSelection = options.confirm || submit;
    confirm.onclick = confirmSelection;
    no60.onclick = () => { setExcluded(!excluded()); control.close(); submit(); };
    input.addEventListener('keydown', event => {
      if (event.key !== 'Enter' || event.isComposing || event.keyCode === 229) return;
      event.preventDefault();
      confirmSelection();
    });
    return {
      tools, excluded, setExcluded,
      term: () => input.value.trim(),
      reset: () => { input.value = ''; setExcluded(false); control.close(); },
      append(params, key, encode = value => value) {
        const term = input.value.trim();
        if (term) params.append(key, encode(term));
        if (excluded()) params.set(key + '_no60', '1');
      }
    };
  }

  function deckBatch(id, picks, submit, chips = document.createElement('span'), batch = null, accumulate = false) {
    const input = document.getElementById(id);
    chips.classList.add('chips');
    chips.setAttribute('aria-live', 'polite');
    let exact = true, expanded = false;
    const source = document.getElementById(input.getAttribute('list'));
    function render() {
      chips.replaceChildren();
      for (const name of picks) {
        const chip = document.createElement('span'), remove = document.createElement('button');
        chip.className = 'chip';
        chip.append(document.createTextNode((name ?? '卡组未识别') + ' '));
        remove.type = 'button';
        remove.textContent = '×';
        remove.setAttribute('aria-label', '移除 ' + name);
        remove.onclick = () => { picks.delete(name); render(); submit(); };
        chip.append(remove);
        chips.append(chip);
      }
    }
    function expand() {
      const term = filter.term().toLocaleLowerCase();
      if (!term) return;
      const matches = [...new Set([...source.options].map(option => option.value))].filter(name =>
        name.toLocaleLowerCase().includes(term) && (!filter.excluded() || !name.startsWith('60')));
      if (!matches.length) {
        batch(input.dataset.candidateLoading === '1' ? '候选仍在加载，请稍后点确定。' :
          '候选中没有匹配；可缩短关键词、手输后点查询，或等待候选更新。');
        return;
      }
      if (accumulate && picks.size && new Set([...picks, ...matches]).size > 100) {
        input.value = '';
        batch('合并后超过 100 个卡组，已保留原选择。请缩小本次关键词范围。');
        return;
      }
      if (matches.length > 100) {
        // Keep one contains condition instead of expanding past the API's
        // explicit-name limit. Ranking is applied by the report before matching.
        picks.clear();
        expanded = false;
        exact = false;
        render();
        batch('当前范围内匹配 ' + matches.length + ' 个历史卡组名，已保留关键词筛选，点查询生效。');
        return;
      }
      if (!accumulate) picks.clear();
      for (const name of matches) picks.add(name);
      expanded = true;
      exact = true;
      input.value = '';
      render();
      batch('已选 ' + picks.size + ' 个卡组，可移除后点查询。');
    }
    const filter = deckFilter(id, submit, {confirm: batch ? expand : null, choose: name => {
      if (picks.size >= 100 && !picks.has(name)) return;
      picks.add(name);
      input.value = '';
      render();
    }, onExclude: value => {
      if (!value) return;
      let removed = 0;
      for (const name of [...picks]) {
        if (typeof name === 'string' && name.startsWith('60')) { picks.delete(name); removed++; }
      }
      if (!removed) return;
      render();
    }});
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.textContent = '清空';
    clear.dataset.uiButton='ui-text';
    filter.tools.append(clear);
    filter.tools.after(chips);
    function reset() { filter.reset(); picks.clear(); exact = true; expanded = false; render(); }
    clear.onclick = () => { reset(); submit(); };
    return {...filter, reset,
      emptySelection: () => expanded && !picks.size && !filter.term(),
      exact: () => !filter.term() && (!picks.size || exact),
      restore: (names, exactMatch) => { exact = exactMatch; for (const name of names) picks.add(name); render(); }
    };
  }
  window.StatisticsAutocomplete = {attach, enhance, deckFilter, deckBatch};
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', enhance);
  else enhance();
})();
