# -*- coding: utf-8 -*-
"""converter.py —— 进制转换步骤演示器（核心算法模块）

负责：在 2 / 8 / 10 / 16 进制之间互相转换，并把每一步中间算式记录下来。
作者：陈冠宇（计算机导论第 3 组，分支 feat/A-converter）

对外只提供一个函数：
    convert(value, src_base, dst_base) -> dict

返回的字典固定包含三个键：
    "result" : str | None  转换结果，例如 "10111"、"-1A"；出错时为 None
    "steps"  : list[str]   每一步的中文说明，按执行顺序排列
    "error"  : str | None  给用户看的错误提示；正常时为 None

为什么这样设计：界面模块（ui.py）只负责“把 steps 一行行打印出来”，
不需要懂进制转换的原理；算法改动也不会影响界面。
"""

# 每一位可能出现的字符。下标即该字符代表的数值：
# "0"->0, "1"->1, ... "9"->9, "A"->10, "B"->11 ... "F"->15
DIGITS = "0123456789ABCDEF"

# 本程序支持的进制。想扩展成任意进制，改这一行即可。
SUPPORTED_BASES = (2, 8, 10, 16)

# 把普通的数字换成漂亮的上下标，例如 (23)₁₀、16⁵。
# 这只是显示上的美化，对计算没有任何影响。
_TO_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_TO_SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def _sub(n):
    """把 10 显示成 ₁₀，用于标注进制。"""
    return str(n).translate(_TO_SUB)


def _sup(n):
    """把 16 显示成 ¹⁶，用于写幂次。"""
    return str(n).translate(_TO_SUP)


# ----------------------------------------------------------------------
# 一、输入解析
# ----------------------------------------------------------------------
def parse_value(value, base):
    """把用户输入解析成「绝对值 + 是否负数 + 规范化后的数字串」。

    参数：
        value : 用户输入，可以是整数（如 23），也可以是字符串（如 "1A"、"-7"）
        base  : 源进制，用于判断哪些字符是合法的

    返回：
        (整数的绝对值, 是否负数, 大写并去掉符号后的数字串)

    出错时抛出 ValueError，消息是直接能给用户看的中文。
    """
    # 第一步：统一成字符串。整数 23 变成 "23"；字符串原样保留。
    text = str(value).strip()

    if text == "":
        raise ValueError("输入不能为空，请先输入一个整数")

    # 第二步：处理正负号。记录下"是负数"，然后把符号从串里摘掉，
    # 后面统一按正数算，最后再把负号加回结果。
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    elif text.startswith("+"):
        text = text[1:]

    if text == "":
        raise ValueError("请输入整数，例如 23 或 -7")

    # 第三步：统一大写，这样用户输 "ff" 和 "FF" 都能认。
    text = text.upper()

    # 第四步：逐字检查。DIGITS[:base] 就是该进制允许的全部字符。
    # 例如 base=2 时是 "01"，用户输 "102" 里的 "2" 就会被拦下。
    allowed = DIGITS[:base]
    for ch in text:
        if ch not in allowed:
            raise ValueError(
                f"「{ch}」不是 {base} 进制里的合法数字（{base} 进制只能用 {allowed}）"
            )

    # 第五步：交给 Python 自带的 int() 换算成十进制。
    # int("1A", 16) 的结果就是 26，这一步不需要我们自己写循环。
    return int(text, base), negative, text


# ----------------------------------------------------------------------
# 二、R 进制 → 十进制：按权展开
# ----------------------------------------------------------------------
def steps_base_to_dec(text, base):
    """演示「按权展开求和」：把 base 进制的数字串还原成十进制数。

    以 (1A)₁₆ 为例，返回的步骤大致是：
        (1A)₁₆ 按权展开 = 1×16¹ + A×16⁰
        = 1×16 + 10×1
        = 16 + 10
        = 26
    """
    steps = []

    # 把每个字符换成它代表的数值：'1'->1, 'A'->10
    values = [DIGITS.index(ch) for ch in text]
    length = len(values)

    # 每一位的"权"：最左边一位最高，往右依次减 1。
    powers = [length - 1 - i for i in range(length)]

    # 第 1 行：写出展开式。
    terms = [f"{DIGITS[v]}×{base}{_sup(p)}" for v, p in zip(values, powers)]
    steps.append(f"({text}){_sub(base)} 按权展开 = " + " + ".join(terms))

    # 第 2 行：把幂算出来，并把字母换成数字，方便肉眼核对。
    expanded = [f"{v}×{base ** p}" for v, p in zip(values, powers)]
    steps.append("= " + " + ".join(expanded))

    # 第 3 行：算出每一项的实际数值。
    products = [v * (base ** p) for v, p in zip(values, powers)]
    steps.append("= " + " + ".join(str(n) for n in products))

    # 第 4 行：求和。
    total = sum(products)
    steps.append(f"= {total}")

    return total, steps


# ----------------------------------------------------------------------
# 三、十进制 → R 进制：除基取余
# ----------------------------------------------------------------------
def steps_dec_to_base(number, base):
    """演示「除基取余，逆序排列」：把十进制整数换成 base 进制的串。

    以 23 转二进制为例，返回的步骤大致是：
        23 ÷ 2 = 11 余 1
        11 ÷ 2 =  5 余 1
        ...
        自下而上读取余数：1 1 1 0 1
    """
    # 特例：0 在任何进制下都是 0，不用除。
    if number == 0:
        return "0", ["0 在任何进制下都是 0，无需转换"]

    # 先把所有除法算完，记成 (被除数, 商, 余数) 三元组。
    records = []
    current = number
    while current > 0:
        # divmod 一次算出「商」和「余数」，比分别写 // 和 % 更清楚。
        quotient, remainder = divmod(current, base)
        records.append((current, quotient, remainder))
        current = quotient  # 拿商继续除，直到商为 0

    # 统一位数宽度，让竖式看起来整齐（像手写除法那样右对齐）。
    width_left = max(len(str(n)) for n, _, _ in records)
    width_mid = max(len(str(q)) for _, q, _ in records)

    steps = []
    remainders = []
    for n, q, r in records:
        steps.append(f"{str(n).rjust(width_left)} ÷ {base} = {str(q).rjust(width_mid)} 余 {r}")
        remainders.append(r)

    # 关键：余数是「先低位后高位」得到的，所以要反过来拼成结果。
    reversed_remainders = list(reversed(remainders))
    result = "".join(DIGITS[r] for r in reversed_remainders)

    steps.append("自下而上读取余数（最后得到的余数是最高位）：")

    # 余数里如果出现 10~15，顺手标注对应的字母，免得读者反应不过来。
    if any(r >= 10 for r in reversed_remainders):
        shown = "  ".join(f"{r}({DIGITS[r]})" for r in reversed_remainders)
        steps.append("  " + shown)
    else:
        steps.append("  " + "  ".join(str(r) for r in reversed_remainders))

    steps.append(f"所以 ({number}){_sub(10)} = ({result}){_sub(base)}")

    return result, steps


# ----------------------------------------------------------------------
# 四、对外主函数
# ----------------------------------------------------------------------
def convert(value, src_base, dst_base):
    """进制转换主入口。参数与返回值见文件开头说明。"""
    # ---------- 1. 校验两个进制参数 ----------
    try:
        src_base = int(src_base)
        dst_base = int(dst_base)
    except (TypeError, ValueError):
        return {
            "result": None,
            "steps": [],
            "error": "进制必须是数字，可选 2 / 8 / 10 / 16",
        }

    base_list = " / ".join(str(b) for b in SUPPORTED_BASES)
    if src_base not in SUPPORTED_BASES:
        return {
            "result": None,
            "steps": [],
            "error": f"源进制不在支持范围内，只能选 {base_list}",
        }
    if dst_base not in SUPPORTED_BASES:
        return {
            "result": None,
            "steps": [],
            "error": f"目标进制不在支持范围内，只能选 {base_list}",
        }

    # ---------- 2. 解析数值（失败就把中文提示交给界面） ----------
    try:
        abs_value, negative, text = parse_value(value, src_base)
    except ValueError as exc:
        return {"result": None, "steps": [], "error": str(exc)}

    # ---------- 3. 源进制与目标进制相同：原样返回 ----------
    if src_base == dst_base:
        result = ("-" if negative else "") + text
        return {
            "result": result,
            "steps": [f"源进制与目标进制都是 {src_base} 进制，不需要转换，结果就是 {result}"],
            "error": None,
        }

    # ---------- 4. 开始演示 ----------
    steps = []

    if negative:
        steps.append("注意：原数是负数。先按正数转换，最后再给结果加上负号。")

    # 第 1 步：先统一变成十进制（十进制是"中转站"）
    if src_base == 10:
        decimal_value = abs_value
        steps.append(f"源进制就是十进制，数值为 {decimal_value}，直接进入下一步。")
        need_expand = False
    else:
        need_expand = True
        steps.append(f"第 1 步：把 ({text}){_sub(src_base)} 按权展开，还原成十进制")
        decimal_value, sub_steps = steps_base_to_dec(text, src_base)
        steps.extend(sub_steps)

    # 第 2 步：十进制转目标进制
    if dst_base == 10:
        result_body = str(decimal_value)
        steps.append(f"目标进制就是十进制，所以结果就是 {result_body}，无需再转换。")
    else:
        if need_expand:
            steps.append("")  # 加个空行，把两大步隔开，读起来更清楚
            steps.append(f"第 2 步：把十进制 {decimal_value} 用除基取余法转为 {dst_base} 进制")
        else:
            steps.append(f"第 1 步：把十进制 {decimal_value} 用除基取余法转为 {dst_base} 进制")
        result_body, sub_steps = steps_dec_to_base(decimal_value, dst_base)
        steps.extend(sub_steps)

    # ---------- 5. 组装最终结果 ----------
    result = ("-" if negative else "") + result_body
    if negative:
        steps.append(f"最后给结果加上负号，得到 {result}")

    return {"result": result, "steps": steps, "error": None}


# ----------------------------------------------------------------------
# 五、直接运行时：在终端里试用（方便自测，不影响 ui.py 调用）
# ----------------------------------------------------------------------
def _demo():
    """在命令行里演示几个典型输入，用于本地验证算法是否正确。"""
    print("=" * 56)
    print("进制转换步骤演示器 —— 本地自测")
    print("=" * 56)

    cases = [
        (23, 10, 2),
        (0, 10, 2),
        (-23, 10, 2),
        (255, 10, 16),
        ("777", 8, 10),
        ("1A", 16, 10),
        ("FF", 16, 2),
        ("abc", 10, 2),
        (10, 10, 7),
        (23, 10, 10),
    ]

    for value, src, dst in cases:
        print(f"\n>>> 输入：{value}，{src} 进制 → {dst} 进制")
        out = convert(value, src, dst)
        if out["error"]:
            print(f"    ✗ 错误提示：{out['error']}")
        else:
            for line in out["steps"]:
                print("    " + line)
            print(f"    【结果】{out['result']}")


if __name__ == "__main__":
    _demo()