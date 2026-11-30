/* Bounded waiting, with explicitly estimated percentages and remaining time. */
(function () {
  'use strict';
  const native = window.fetch.bind(window);
  const DEFAULT_LIMIT_MS = 300000;
  const ESTIMATE_MS = {'card-report':15000, matrix:5000, recordings:30000, roster:20000, 'cards-extra':20000};
  const HISTORY_KEY = 'statistics-query-estimates-v1';
  let generation = 0, formGeneration = 0;
  let progress = null, progressFill = null, waitingTimer = null;
  function hideWaiting() {
    clearInterval(waitingTimer);
    waitingTimer = null;
    if (progress) { progress.hidden = true; progress.style.display = 'none'; }
    const node = document.getElementById('statistics-refresh-note');
    if (node && node.dataset.waiting === 'true') node.hidden = true;
  }
  for (const event of ['input', 'change', 'reset']) {
    document.addEventListener(event, () => { formGeneration++; hideWaiting(); }, true);
  }
  function notice(text, waiting = false, percent = null) {
    let node = document.getElementById('statistics-refresh-note');
    if (!node) {
      node = document.createElement('p');
      node.id = 'statistics-refresh-note';
      node.setAttribute('role', 'status');
      node.style.cssText = 'padding:10px 14px;background:#fff5df;color:#79541b;border-radius:8px';
      (document.querySelector('main') || document.body).prepend(node);
    }
    node.dataset.waiting = String(waiting);
    node.hidden = !text;
    let label = node.querySelector('.statistics-progress-label');
    if (!label) {
      label = document.createElement('span');
      label.className = 'statistics-progress-label';
      node.replaceChildren(label);
    }
    label.textContent = text;
    if (waiting) {
      if (!progress) {
        progress = document.createElement('span');
        progress.id = 'statistics-progress';
        progress.setAttribute('role', 'progressbar');
        progress.setAttribute('aria-label', '统计查询估算进度');
        progress.setAttribute('aria-valuemin', '0');
        progress.setAttribute('aria-valuemax', '100');
        progress.style.cssText = 'margin-top:8px;height:8px;width:100%;max-width:520px;border-radius:4px;background:#dbe4ed;overflow:hidden';
        progressFill = document.createElement('span');
        progressFill.style.cssText = 'display:block;height:100%;background:#2563eb;border-radius:4px';
        progress.append(progressFill);
        node.append(progress);
      }
      progress.hidden = false;
      progress.style.display = 'block';
      if (percent === null) progress.removeAttribute('aria-valuenow');
      else {
        progress.setAttribute('aria-valuenow', String(percent));
        progressFill.style.width = percent + '%';
      }
      progress.setAttribute('aria-valuetext', text);
    } else {
      hideWaiting();
    }
  }
  function history() {
    try {
      const data = JSON.parse(sessionStorage.getItem(HISTORY_KEY) || '[]');
      return Array.isArray(data) ? data.filter(row => Array.isArray(row) && typeof row[0] === 'string' &&
        Number.isFinite(row[1]) && row[1] >= 1000 && row[1] <= DEFAULT_LIMIT_MS &&
        Number.isFinite(row[2]) && Date.now() - row[2] < 86400000).slice(-32) : [];
    } catch (_) { return []; }
  }
  function statusText(text) {
    const node = document.getElementById('status');
    if (node) node.textContent = text;
  }
  function pause(ms, signal) {
    return new Promise((resolve, reject) => {
      const abort = () => {
        clearTimeout(timer);
        if (signal) signal.removeEventListener('abort', abort);
        reject(new DOMException('已取消', 'AbortError'));
      };
      const timer = setTimeout(() => {
        if (signal) signal.removeEventListener('abort', abort);
        resolve();
      }, ms);
      if (signal) {
        if (signal.aborted) abort();
        else signal.addEventListener('abort', abort, {once:true});
      }
    });
  }
  const delay = n => Math.min(30000, 3000 * Math.pow(1.5, Math.min(n, 7)));
  window.fetch = async function (input, options) {
    const raw = typeof input === 'string' ? input : input.url;
    const url = new URL(raw, location.href), kind = url.pathname.split('/').pop();
    if (url.origin !== location.origin ||
        !['roster', 'recordings', 'card-report', 'matrix', 'cards-extra'].includes(kind)) {
      return native(input, options);
    }
    const signal = (options && options.signal) || (input && input.signal);
    const started = Date.now();
    const waitLimit = Number(window.__statisticsWaitLimitMs) || DEFAULT_LIMIT_MS;
    const deadline = started + waitLimit;
    const current = ++generation, form = formGeneration;
    if (signal) signal.addEventListener('abort', () => {
      if (current === generation) hideWaiting();
    }, {once:true});
    const valid = () => current === generation && form === formGeneration && !(signal && signal.aborted);
    const signature = JSON.stringify([kind, url.search, (options && options.method) || 'GET',
      String((options && options.body) || '')]);
    const previous = history().find(row => row[0] === signature);
    let estimate = previous ? Math.round(previous[1] * 1.2) : ESTIMATE_MS[kind];
    let source = previous ? '参考同条件上次耗时' : '初次估算';
    let phaseStarted = started, queued = false, background = false;
    let label = '正在查询', savedMessage = '';
    const tick = () => {
      if (!valid()) { hideWaiting(); return; }
      const waited = Math.floor((Date.now() - started) / 1000);
      const elapsed = Date.now() - phaseStarted;
      let text, percent;
      if (queued) {
        percent = 0;
        text = label + '，估算进度 0%；预计计算约 ' + Math.ceil(estimate / 1000) +
          ' 秒，排队时长待定（已等待 ' + waited + ' 秒）。';
      } else if (elapsed >= estimate) {
        percent = null;
        text = label + '，已超出预计耗时，剩余时间暂无法估算（已等待 ' + waited + ' 秒）。';
      } else {
        percent = Math.max(0, Math.min(99, Math.floor(elapsed / estimate * 100)));
        text = label + '，估算进度 ' + percent + '%，预计还需约 ' +
          Math.ceil((estimate - elapsed) / 1000) + ' 秒（已等待 ' + waited + ' 秒；' + source + '）。';
      }
      notice(savedMessage + text, true, percent);
    };
    const waiting = (text, isQueued = false) => {
      if (queued && !isQueued) phaseStarted = Date.now();
      label = text;
      queued = isQueued;
      tick();
      if (!waitingTimer) waitingTimer = setInterval(tick, 1000);
    };
    const remember = () => {
      const elapsed = Date.now() - phaseStarted;
      // Fast cached responses must not teach a cold computation an unrealistically short ETA.
      if (elapsed < 1000 || elapsed > DEFAULT_LIMIT_MS || queued) return;
      try {
        const rows = history().filter(row => row[0] !== signature);
        rows.push([signature, elapsed, Date.now()]);
        sessionStorage.setItem(HISTORY_KEY, JSON.stringify(rows.slice(-32)));
      } catch (_) {}
    };
    hideWaiting();
    waiting('正在查询');
    try {
    for (let attempt = 0; ; attempt++) {
      if (!valid()) throw new DOMException('条件已变，请重新查询', 'AbortError');
      const response = await native(input, options);
      if (!valid()) throw new DOMException('条件已变，请重新查询', 'AbortError');
      if (response.status === 503) {
        let payload;
        try { payload = await response.clone().json(); } catch (_) {}
        if (payload && payload.code === 'query_timeout') {
          const message = (payload.error || '本次查询已超时，请稍后查询或缩小筛选范围。') +
            ' 本次筛选尚未完成，页面已有表格仍为上次成功结果。';
          statusText(message);
          notice(message);
          throw new Error(message);
        }
        if (payload && ['query_busy', 'resource_busy'].includes(payload.code)) {
          if (Date.now() >= deadline) {
            const message = '统计等待已结束（已等待 ' + Math.round((Date.now() - started) / 1000) +
              ' 秒）。后台受理的任务完成后会保存结果，请稍后查询或缩小筛选范围。页面已有表格仍为上次成功结果。';
            statusText(message);
            notice(message);
            throw new Error(message);
          }
          const state = payload.task_state;
          const serverEstimate = Number(payload.estimate_ms);
          if (serverEstimate >= 1000 && serverEstimate <= DEFAULT_LIMIT_MS) {
            estimate = Math.round(serverEstimate * 1.2);
            source = '参考同条件历史耗时';
          }
          const label = payload.code === 'resource_busy' ? '等待空闲资源' :
            state === 'running' ? '正在计算' : state === 'queued' ? '等待计算' : '等待后台结果';
          const message = label + '，已等待 ' + Math.round((Date.now() - started) / 1000) + ' 秒。';
          statusText(message);
          waiting(label, payload.code === 'resource_busy' || state === 'queued');
          await pause(Math.min(delay(attempt), deadline - Date.now()), signal);
          continue;
        }
      }
      const state = response.headers.get('X-Statistics-State');
      if (response.ok && ['refreshing', 'stale'].includes(state)) {
        const stamp = Number(response.headers.get('X-Statistics-Saved-At'));
        savedMessage = '当前显示 ' + new Date(stamp * 1000).toLocaleString('zh-CN') + ' 保存的上次统计结果。';
        background = true;
        waiting('正在更新');
        (async () => {
          try {
          for (let attempt = 0; Date.now() < deadline; attempt++) {
            await pause(Math.min(delay(attempt), deadline - Date.now()), signal);
            if (!valid() || document.hidden) return;
            const next = await native(input, options);
            if (!valid()) return;
            if (next.ok && Number(next.headers.get('X-Statistics-Saved-At')) > stamp) {
              remember();
              notice('统计已更新。');
              window.dispatchEvent(new CustomEvent('statistics-result-ready', {detail:{kind}}));
              return;
            }
            if (next.status === 503) {
              let payload;
              try { payload = await next.clone().json(); } catch (_) {}
              if (payload && payload.code === 'query_timeout') break;
            }
          }
          if (valid()) notice('仍在等待更新，已保留上次结果；可稍后点击查询。');
          } finally {
            if (current === generation) hideWaiting();
          }
        })().catch(() => {});
      } else if (response.ok) {
        remember();
        notice('');
      } else if (response.status === 503) {
        notice('本次等待已结束，请稍后查询。');
      }
      return response;
    }
    } finally {
      if (current === generation && !background) hideWaiting();
    }
  };
})();
