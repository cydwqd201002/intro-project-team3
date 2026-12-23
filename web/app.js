(function () {
  'use strict';

  const $ = function (selector, root) {
    return (root || document).querySelector(selector);
  };
  const $$ = function (selector, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(selector));
  };

  const state = {
    convert: { src: 10, dst: 2 },
    comp: { op: '+', bits: 8 }
  };

  /* ?static=1 关闭动画，方便截图或不想看动画时使用 */
  try {
    if (new URLSearchParams(window.location.search).get('static') === '1') {
      document.body.classList.add('static');
    }
  } catch (err) {
    /* 忽略旧浏览器不支持 URLSearchParams 的情况 */
  }

  function esc(value) {
    return String(value).replace(/[&<>"']/g, function (ch) {
      return ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
      })[ch];
    });
  }

  function bitsHtml(bits) {
    if (bits === null || bits === undefined) {
      return '<span class="na">无法表示</span>';
    }
    const text = String(bits);
    return '<span class="sign">' + esc(text[0]) + '</span>' + esc(text.slice(1));
  }

  function syncSegmented(container, attr, value) {
    $$('button', container).forEach(function (button) {
      button.classList.toggle('active', String(button.dataset[attr]) === String(value));
    });
  }

  /* ------------------------------------------------------------------
   * 进制转换
   * ------------------------------------------------------------------ */
  const convValue = $('#conv-value');
  const srcBases = $('#src-bases');
  const dstBases = $('#dst-bases');
  const convResult = $('#conv-result');

  function renderStepLine(line, index) {
    if (line === '') {
      return '<div class="step-spacer" style="--i:' + index + '"></div>';
    }

    let cls = 'step-line';
    if (/^第\s*\d+\s*步/.test(line)) {
      cls = 'step-title';
    } else if (line.indexOf('÷') !== -1) {
      cls += ' division';
    } else if (line.indexOf('所以') === 0) {
      cls += ' conclude';
    } else if (line.indexOf('自下而上') === 0) {
      cls += ' note';
    }

    return '<div class="' + cls + '" style="--i:' + index + '">' +
      esc(line) + '</div>';
  }

  function renderConversion(res, src, dst, rawValue) {
    if (res.error) {
      convResult.innerHTML = '<div class="error-box"><strong>无法转换：</strong>' +
        esc(res.error) + '</div>';
      return;
    }

    const valueLabel = String(rawValue).trim();
    const steps = res.steps.map(renderStepLine).join('');

    convResult.innerHTML =
      '<div class="result-hero">' +
        '<span class="base-tag">(' + esc(valueLabel) + ')<sub>' + src + '</sub></span>' +
        '<span class="equals">=</span>' +
        '<span class="base-tag result">(' + esc(res.result) + ')<sub>' + dst + '</sub></span>' +
      '</div>' +
      '<div class="steps">' + steps + '</div>';
  }

  function runConversion() {
    const value = convValue.value;
    const src = state.convert.src;
    const dst = state.convert.dst;
    const res = window.DemoLogic.convert(value, src, dst);
    renderConversion(res, src, dst, value);
  }

  $$('button', srcBases).forEach(function (button) {
    button.addEventListener('click', function () {
      state.convert.src = Number(button.dataset.base);
      syncSegmented(srcBases, 'base', state.convert.src);
    });
  });

  $$('button', dstBases).forEach(function (button) {
    button.addEventListener('click', function () {
      state.convert.dst = Number(button.dataset.base);
      syncSegmented(dstBases, 'base', state.convert.dst);
    });
  });

  $$('#conv-presets .preset').forEach(function (button) {
    button.addEventListener('click', function () {
      convValue.value = button.dataset.value;
      state.convert.src = Number(button.dataset.src);
      state.convert.dst = Number(button.dataset.dst);
      syncSegmented(srcBases, 'base', state.convert.src);
      syncSegmented(dstBases, 'base', state.convert.dst);
      runConversion();
    });
  });

  $('#conv-run').addEventListener('click', runConversion);
  convValue.addEventListener('keydown', function (event) {
    if (event.key === 'Enter') {
      event.preventDefault();
      runConversion();
    }
  });

  /* ------------------------------------------------------------------
   * 补码加减法
   * ------------------------------------------------------------------ */
  const compA = $('#comp-a');
  const compB = $('#comp-b');
  const compOp = $('#comp-op');
  const compBits = $('#comp-bits');
  const compResult = $('#comp-result');

  function renderCompError(message) {
    compResult.innerHTML = '<div class="error-box"><strong>输入有误：</strong>' +
      esc(message) + '</div>';
  }

  function codeRow(label, value) {
    return '<div class="code-row">' +
      '<span class="code-label">' + label + '</span>' +
      '<span class="code-bits">' + bitsHtml(value) + '</span>' +
    '</div>';
  }

  function renderComplement(data) {
    const bits = data.bits;
    const aCodes = data.aCodes;
    const bCodes = data.bCodes;

    const verdict = data.overflow
      ? '<span class="verdict bad">⚠ 发生溢出</span>' +
        '<span class="verdict-note">预期结果超出 ' + bits + ' 位有符号数的表示范围</span>'
      : '<span class="verdict good">✓ 未发生溢出</span>' +
        '<span class="verdict-note">补码还原成十进制：' + data.decimalResult + '</span>';

    const bDisplay = data.originalB < 0
      ? '(' + data.originalB + ')'
      : String(data.originalB);
    const expr = data.originalA + ' ' +
      (data.originalOp === '-' ? '−' : '+') + ' ' +
      bDisplay;
    const resultPart = data.overflow ? '→ 溢出' : '= ' + data.decimalResult;

    const notesHtml = data.notes.length
      ? '<ul class="notes">' + data.notes.map(function (note) {
          return '<li>' + esc(note) + '</li>';
        }).join('') + '</ul>'
      : '';

    const bCaption = data.originalOp === '-'
      ? '<div class="code-caption">原式中的 B = ' + esc(data.originalB) +
        '，此处按 −B = ' + esc(data.b) + ' 处理</div>'
      : '';

    const addition = data.addition;
    const carryText = '最高位进位 ' + addition.carry;

    compResult.innerHTML =
      '<div class="comp-verdict-row">' + verdict + '</div>' +
      '<div class="big-expression ' + (data.overflow ? 'over' : '') + '">' +
        esc(expr) + ' <span class="res">' + esc(resultPart) + '</span>' +
      '</div>' +
      notesHtml +
      '<div class="code-grid">' +
        '<div class="code-card">' +
          '<h3>数据 A = ' + esc(data.a) + '</h3>' +
          codeRow('原码', aCodes.original) +
          codeRow('反码', aCodes.inverse) +
          codeRow('补码', aCodes.complement) +
        '</div>' +
        '<div class="code-card">' +
          '<h3>数据 B = ' + esc(data.b) + '</h3>' +
          bCaption +
          codeRow('原码', bCodes.original) +
          codeRow('反码', bCodes.inverse) +
          codeRow('补码', bCodes.complement) +
        '</div>' +
      '</div>' +
      '<div class="addition-card">' +
        '<div class="addition-head">' +
          '<h3>补码加法</h3>' +
          '<span class="addition-expr">' + esc(data.a) + ' + (' + esc(data.b) + ')</span>' +
        '</div>' +
        '<div class="add-line">' +
          '<span class="add-op"></span>' +
          '<span class="add-bits">' + bitsHtml(aCodes.complement) + '</span>' +
        '</div>' +
        '<div class="add-line">' +
          '<span class="add-op">+</span>' +
          '<span class="add-bits">' + bitsHtml(bCodes.complement) + '</span>' +
        '</div>' +
        '<div class="add-line rule">' +
          '<span class="add-op"></span>' +
          '<span class="add-bits">' + '-'.repeat(bits) + '</span>' +
        '</div>' +
        '<div class="add-line">' +
          '<span class="add-op"></span>' +
          '<span class="add-bits">' + bitsHtml(addition.result) + '</span>' +
          '<span class="add-carry">' + esc(carryText) + '</span>' +
        '</div>' +
      '</div>' +
      '<div class="comp-foot">' +
        '<span>位宽：' + bits + ' 位</span>' +
        '<span>有符号数范围：' + data.low + ' ~ ' + data.high + '</span>' +
        '<span>溢出判断：' + (data.overflow ? '同号相加，结果异号 → 发生溢出' : '未发生溢出') + '</span>' +
      '</div>';
  }

  function runComplement() {
    const aText = compA.value.trim();
    const bText = compB.value.trim();

    if (!/^[+-]?\d+$/.test(aText) || !/^[+-]?\d+$/.test(bText)) {
      renderCompError('输入格式错误，请重新输入整数');
      return;
    }

    const a = Number(aText);
    const b = Number(bText);

    try {
      const data = window.DemoLogic.simulateComplement(
        a, b, state.comp.op, state.comp.bits
      );
      renderComplement(data);
    } catch (err) {
      renderCompError(err.message);
    }
  }

  compOp.addEventListener('click', function (event) {
    const button = event.target.closest('button[data-op]');
    if (!button) return;
    state.comp.op = button.dataset.op;
    syncSegmented(compOp, 'op', state.comp.op);
  });

  compBits.addEventListener('click', function (event) {
    const button = event.target.closest('button[data-bits]');
    if (!button) return;
    state.comp.bits = Number(button.dataset.bits);
    syncSegmented(compBits, 'bits', state.comp.bits);
  });

  $$('#comp-presets .preset').forEach(function (button) {
    button.addEventListener('click', function () {
      compA.value = button.dataset.a;
      compB.value = button.dataset.b;
      state.comp.op = button.dataset.op;
      state.comp.bits = Number(button.dataset.bits);
      syncSegmented(compOp, 'op', state.comp.op);
      syncSegmented(compBits, 'bits', state.comp.bits);
      runComplement();
    });
  });

  $('#comp-run').addEventListener('click', runComplement);
  [compA, compB].forEach(function (input) {
    input.addEventListener('keydown', function (event) {
      if (event.key === 'Enter') {
        event.preventDefault();
        runComplement();
      }
    });
  });

  /* ------------------------------------------------------------------
   * 选项卡 / 全屏
   * ------------------------------------------------------------------ */
  const tabs = $$('.tab');
  const panels = $$('.panel');

  function activateTab(name) {
    tabs.forEach(function (tab) {
      const active = tab.dataset.tab === name;
      tab.classList.toggle('active', active);
      tab.setAttribute('aria-selected', active ? 'true' : 'false');
    });
    panels.forEach(function (panel) {
      panel.classList.toggle('active', panel.id === 'panel-' + name);
    });
  }

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      activateTab(tab.dataset.tab);
    });
  });

  const fullscreenBtn = $('#fullscreen-btn');

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      if (document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().catch(function () {});
      }
    } else if (document.exitFullscreen) {
      document.exitFullscreen().catch(function () {});
    }
  }

  fullscreenBtn.addEventListener('click', toggleFullscreen);
  document.addEventListener('fullscreenchange', function () {
    fullscreenBtn.textContent = document.fullscreenElement ? '退出全屏' : '全屏演示';
  });

  document.addEventListener('keydown', function (event) {
    const tag = (event.target && event.target.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || event.ctrlKey || event.metaKey || event.altKey) {
      return;
    }
    if (event.key === '1') {
      activateTab('convert');
    } else if (event.key === '2') {
      activateTab('complement');
    } else if (event.key.toLowerCase() === 'f') {
      toggleFullscreen();
    }
  });

  /* 初始状态下先把默认示例算出来，页面一打开就能看到效果 */
  runConversion();
  runComplement();

  /* 支持通过 URL 参数直接定位演示数据，例如：
   *   ?tab=complement&a=-128&b=1&op=%2B&bits=8
   *   ?value=1A&src=16&dst=10
   */
  try {
    const params = new URLSearchParams(window.location.search);
    const initialTab = params.get('tab') ||
      (window.location.hash === '#complement' ? 'complement' : 'convert');
    activateTab(initialTab === 'complement' ? 'complement' : 'convert');

    if (params.has('value')) {
      convValue.value = params.get('value');
      if (params.has('src')) {
        state.convert.src = Number(params.get('src'));
        syncSegmented(srcBases, 'base', state.convert.src);
      }
      if (params.has('dst')) {
        state.convert.dst = Number(params.get('dst'));
        syncSegmented(dstBases, 'base', state.convert.dst);
      }
      runConversion();
    }

    if (params.has('a') || params.has('b')) {
      if (params.has('a')) compA.value = params.get('a');
      if (params.has('b')) compB.value = params.get('b');
      if (params.has('op')) {
        const op = params.get('op');
        if (op === '+' || op === '-') {
          state.comp.op = op;
          syncSegmented(compOp, 'op', op);
        }
      }
      if (params.has('bits')) {
        const bits = Number(params.get('bits'));
        if (bits === 8 || bits === 16) {
          state.comp.bits = bits;
          syncSegmented(compBits, 'bits', bits);
        }
      }
      runComplement();
    }
  } catch (err) {
    activateTab('convert');
  }
})();
