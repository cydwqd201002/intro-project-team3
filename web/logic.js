/*
 * logic.js —— 进制转换与补码演示器的核心算法（浏览器 / Node 通用）
 *
 * 行为与仓库里的 converter.py / complement.py 保持一致：
 *   - convert(value, srcBase, dstBase) -> { result, steps, error }
 *   - simulateComplement(a, b, op, bits) -> 结构化结果，非法输入抛出 Error
 */
(function (global) {
  'use strict';

  const DIGITS = '0123456789ABCDEF';
  const SUPPORTED_BASES = [2, 8, 10, 16];
  const SUB = '₀₁₂₃₄₅₆₇₈₉';
  const SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹';

  function sub(n) {
    return String(n).split('').map(function (ch) {
      return SUB[Number(ch)];
    }).join('');
  }

  function sup(n) {
    return String(n).split('').map(function (ch) {
      return SUP[Number(ch)];
    }).join('');
  }

  /* ------------------------------------------------------------------
   * 进制转换
   * ------------------------------------------------------------------ */
  function parseValue(value, base) {
    let text = String(value).trim();
    if (text === '') {
      throw new Error('输入不能为空，请先输入一个整数');
    }

    let negative = false;
    if (text[0] === '-') {
      negative = true;
      text = text.slice(1);
    } else if (text[0] === '+') {
      text = text.slice(1);
    }

    if (text === '') {
      throw new Error('请输入整数，例如 23 或 -7');
    }

    text = text.toUpperCase();
    const allowed = DIGITS.slice(0, base);
    for (const ch of text) {
      if (!allowed.includes(ch)) {
        throw new Error(
          '「' + ch + '」不是 ' + base + ' 进制里的合法数字（' +
          base + ' 进制只能用 ' + allowed + '）'
        );
      }
    }

    return { absValue: parseInt(text, base), negative: negative, text: text };
  }

  function stepsBaseToDec(text, base) {
    const values = text.split('').map(function (ch) {
      return DIGITS.indexOf(ch);
    });
    const length = values.length;
    const powers = values.map(function (_, i) {
      return length - 1 - i;
    });

    const terms = values.map(function (v, i) {
      return DIGITS[v] + '×' + base + sup(powers[i]);
    });
    const expanded = values.map(function (v, i) {
      return v + '×' + Math.pow(base, powers[i]);
    });
    const products = values.map(function (v, i) {
      return v * Math.pow(base, powers[i]);
    });
    const total = products.reduce(function (a, b) { return a + b; }, 0);

    const lines = [
      '(' + text + ')' + sub(base) + ' 按权展开 = ' + terms.join(' + '),
      '= ' + expanded.join(' + '),
      '= ' + products.join(' + '),
      '= ' + total
    ];
    return { total: total, lines: lines };
  }

  function stepsDecToBase(number, base) {
    if (number === 0) {
      return { result: '0', lines: ['0 在任何进制下都是 0，无需转换'] };
    }

    const records = [];
    let current = number;
    while (current > 0) {
      const quotient = Math.floor(current / base);
      const remainder = current % base;
      records.push({ n: current, q: quotient, r: remainder });
      current = quotient;
    }

    const widthLeft = Math.max.apply(null, records.map(function (x) {
      return String(x.n).length;
    }));
    const widthMid = Math.max.apply(null, records.map(function (x) {
      return String(x.q).length;
    }));

    const rows = records.map(function (x) {
      return String(x.n).padStart(widthLeft) +
        ' ÷ ' + base + ' = ' +
        String(x.q).padStart(widthMid) + ' 余 ' + x.r;
    });

    const reversed = records.map(function (x) { return x.r; }).reverse();
    const result = reversed.map(function (r) { return DIGITS[r]; }).join('');

    const lines = rows.slice();
    lines.push('自下而上读取余数（最后得到的余数是最高位）：');
    if (reversed.some(function (r) { return r >= 10; })) {
      lines.push('  ' + reversed.map(function (r) {
        return r + '(' + DIGITS[r] + ')';
      }).join('  '));
    } else {
      lines.push('  ' + reversed.join('  '));
    }
    lines.push('所以 (' + number + ')' + sub(10) + ' = (' + result + ')' + sub(base));

    return { result: result, lines: lines };
  }

  function convert(value, srcBase, dstBase) {
    const src = Number(srcBase);
    const dst = Number(dstBase);

    if (!Number.isInteger(src) || !Number.isInteger(dst)) {
      return {
        result: null,
        steps: [],
        error: '进制必须是数字，可选 2 / 8 / 10 / 16'
      };
    }

    const baseList = SUPPORTED_BASES.join(' / ');
    if (!SUPPORTED_BASES.includes(src)) {
      return {
        result: null,
        steps: [],
        error: '源进制不在支持范围内，只能选 ' + baseList
      };
    }
    if (!SUPPORTED_BASES.includes(dst)) {
      return {
        result: null,
        steps: [],
        error: '目标进制不在支持范围内，只能选 ' + baseList
      };
    }

    let parsed;
    try {
      parsed = parseValue(value, src);
    } catch (err) {
      return { result: null, steps: [], error: err.message };
    }

    const absValue = parsed.absValue;
    const negative = parsed.negative;
    const text = parsed.text;

    if (src === dst) {
      const sameResult = (negative ? '-' : '') + text;
      return {
        result: sameResult,
        steps: [
          '源进制与目标进制都是 ' + src + ' 进制，不需要转换，结果就是 ' + sameResult
        ],
        error: null
      };
    }

    const steps = [];
    if (negative) {
      steps.push('注意：原数是负数。先按正数转换，最后再给结果加上负号。');
    }

    let decimalValue;
    let needExpand = false;

    if (src === 10) {
      decimalValue = absValue;
      steps.push('源进制就是十进制，数值为 ' + decimalValue + '，直接进入下一步。');
    } else {
      needExpand = true;
      steps.push('第 1 步：把 (' + text + ')' + sub(src) + ' 按权展开，还原成十进制');
      const exp = stepsBaseToDec(text, src);
      decimalValue = exp.total;
      steps.push.apply(steps, exp.lines);
    }

    let resultBody;
    if (dst === 10) {
      resultBody = String(decimalValue);
      steps.push('目标进制就是十进制，所以结果就是 ' + resultBody + '，无需再转换。');
    } else {
      if (needExpand) {
        steps.push('');
        steps.push('第 2 步：把十进制 ' + decimalValue + ' 用除基取余法转为 ' + dst + ' 进制');
      } else {
        steps.push('第 1 步：把十进制 ' + decimalValue + ' 用除基取余法转为 ' + dst + ' 进制');
      }
      const decToBase = stepsDecToBase(decimalValue, dst);
      resultBody = decToBase.result;
      steps.push.apply(steps, decToBase.lines);
    }

    const result = (negative ? '-' : '') + resultBody;
    if (negative) {
      steps.push('最后给结果加上负号，得到 ' + result);
    }

    return { result: result, steps: steps, error: null };
  }

  /* ------------------------------------------------------------------
   * 补码 / 原码 / 反码
   * ------------------------------------------------------------------ */
  function signedRange(bits) {
    return {
      low: -(2 ** (bits - 1)),
      high: 2 ** (bits - 1) - 1
    };
  }

  function checkBits(bits) {
    if (bits !== 8 && bits !== 16) {
      throw new Error('位宽只能是 8 或 16');
    }
  }

  function checkValue(num, bits) {
    if (!Number.isInteger(num)) {
      throw new Error('请输入整数');
    }
    const range = signedRange(bits);
    if (num < range.low || num > range.high) {
      throw new Error(
        num + ' 超出 ' + bits + ' 位有符号数范围（' +
        range.low + ' ~ ' + range.high + '）'
      );
    }
  }

  function binaryOf(num, bits) {
    // 负数按模 2^bits 转成补码位串（16 位以内用普通 Number 即可精确表示）
    let value = num;
    if (value < 0) {
      value += (1 << bits);
    }
    return value.toString(2).padStart(bits, '0');
  }

  function getOriginalCode(num, bits) {
    bits = bits === undefined ? 8 : bits;
    checkBits(bits);
    checkValue(num, bits);
    const range = signedRange(bits);
    if (num === range.low) {
      return null; // 最小负数没有对应位宽的原码
    }
    if (num >= 0) {
      return '0' + num.toString(2).padStart(bits - 1, '0');
    }
    return '1' + Math.abs(num).toString(2).padStart(bits - 1, '0');
  }

  function getInverseCode(num, bits) {
    bits = bits === undefined ? 8 : bits;
    checkBits(bits);
    checkValue(num, bits);
    const orig = getOriginalCode(num, bits);
    if (orig === null) {
      return null; // 最小负数没有对应位宽的反码
    }
    if (num >= 0) {
      return orig;
    }
    return '1' + orig.slice(1).split('').map(function (ch) {
      return ch === '1' ? '0' : '1';
    }).join('');
  }

  function getComplementCode(num, bits) {
    bits = bits === undefined ? 8 : bits;
    checkBits(bits);
    checkValue(num, bits);
    return binaryOf(num, bits);
  }

  function addBinary(binA, binB) {
    if (binA.length !== binB.length) {
      throw new Error('两个二进制数的长度必须相同');
    }
    const result = [];
    let carry = 0;
    for (let i = binA.length - 1; i >= 0; i -= 1) {
      const bitSum = Number(binA[i]) + Number(binB[i]) + carry;
      result.push(String(bitSum % 2));
      carry = Math.floor(bitSum / 2);
    }
    return { result: result.reverse().join(''), carry: carry };
  }

  function checkOverflow(numA, numB, resultComp) {
    if ((numA >= 0) !== (numB >= 0)) {
      return false;
    }
    const resultNegative = resultComp[0] === '1';
    return resultNegative !== (numA < 0);
  }

  function simulateComplement(a, b, opType, bits) {
    bits = bits === undefined ? 8 : bits;
    checkBits(bits);
    checkValue(a, bits);
    checkValue(b, bits);
    if (opType !== '+' && opType !== '-') {
      throw new Error('运算符只能是 + 或 -');
    }

    const range = signedRange(bits);
    const originalA = a;
    const originalB = b;
    const originalOp = opType;

    let operandB = b;
    let effectiveOp = opType;
    const notes = [];

    if (opType === '-') {
      operandB = -b;
      effectiveOp = '+';
      notes.push('减法转换为加法: A + (-B) = ' + a + ' + (' + operandB + ')');
      if (operandB < range.low || operandB > range.high) {
        notes.push(
          '注意：-B = ' + operandB + ' 超出 ' + bits +
          ' 位有符号数范围，按模 2^' + bits + ' 的补码运算处理'
        );
      }
    }

    const bInRange = operandB >= range.low && operandB <= range.high;

    const aCodes = {
      original: getOriginalCode(originalA, bits),
      inverse: getInverseCode(originalA, bits),
      complement: getComplementCode(originalA, bits)
    };

    const bCodes = {
      original: bInRange ? getOriginalCode(operandB, bits) : null,
      inverse: bInRange ? getInverseCode(operandB, bits) : null,
      complement: bInRange ? getComplementCode(operandB, bits) : binaryOf(operandB, bits)
    };

    const addition = addBinary(aCodes.complement, bCodes.complement);
    const overflow = bInRange
      ? checkOverflow(originalA, operandB, addition.result)
      : !(originalA + operandB >= range.low && originalA + operandB <= range.high);

    let decimalResult = null;
    if (!overflow) {
      decimalResult = parseInt(addition.result, 2);
      if (addition.result[0] === '1') {
        decimalResult -= (1 << bits);
      }
    }

    return {
      originalA: originalA,
      originalB: originalB,
      originalOp: originalOp,
      a: originalA,
      b: operandB,
      op: effectiveOp,
      bits: bits,
      low: range.low,
      high: range.high,
      notes: notes,
      aCodes: aCodes,
      bCodes: bCodes,
      bInRange: bInRange,
      addition: addition,
      overflow: overflow,
      decimalResult: decimalResult
    };
  }

  const api = {
    convert: convert,
    simulateComplement: simulateComplement,
    getOriginalCode: getOriginalCode,
    getInverseCode: getInverseCode,
    getComplementCode: getComplementCode,
    addBinary: addBinary,
    checkOverflow: checkOverflow,
    parseValue: parseValue
  };

  global.DemoLogic = api;
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
