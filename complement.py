# 文件名: complement.py
# 功能: 模拟 CPU 的补码加减法，展示原码、反码、补码的转换过程及溢出判断。
# 作者: 樊浩然（团队第三组）

def _check_bits(bits):
    """校验位宽：只支持 8 位和 16 位。"""
    if bits not in (8, 16):
        raise ValueError("位宽只能是 8 或 16")


def _signed_range(bits):
    """返回 bits 位有符号整数的取值范围 (最小值, 最大值)。"""
    return -(1 << (bits - 1)), (1 << (bits - 1)) - 1


def _check_value(num, bits):
    """校验整数是否落在 bits 位有符号数的表示范围内。"""
    if not isinstance(num, int) or isinstance(num, bool):
        raise ValueError("请输入整数")
    low, high = _signed_range(bits)
    if not low <= num <= high:
        raise ValueError(f"{num} 超出 {bits} 位有符号数范围（{low} ~ {high}）")


def _twos_complement_bits(num, bits):
    """把整数按模 2^bits 转成 bits 位补码字符串。"""
    return format(num & ((1 << bits) - 1), f"0{bits}b")


def _code_text(code):
    """原码/反码无法表示最小负数时返回可读提示。"""
    return code if code is not None else "无法表示"


def get_original_code(num, bits=8):
    """获取原码字符串 (最高位为符号位，0正1负)

    注意：bits 位原码只能表示 -(2^(bits-1)-1) ~ 2^(bits-1)-1；
    最小值（8 位的 -128、16 位的 -32768）没有对应的原码，返回 None。
    """
    _check_bits(bits)
    _check_value(num, bits)
    low, _ = _signed_range(bits)
    if num == low:
        return None
    if num >= 0:
        return '0' + bin(num)[2:].zfill(bits - 1)
    return '1' + bin(-num)[2:].zfill(bits - 1)


def get_inverse_code(num, bits=8):
    """获取反码字符串 (正数同原码，负数符号位不变，其余取反)

    最小值没有 bits 位反码表示，返回 None（与 get_original_code 一致）。
    """
    _check_bits(bits)
    _check_value(num, bits)
    orig = get_original_code(num, bits)
    if orig is None:
        return None
    if num >= 0:
        return orig
    # 符号位不变，数值位取反
    inverse = ''.join('0' if c == '1' else '1' for c in orig[1:])
    return '1' + inverse


def get_complement_code(num, bits=8):
    """获取补码字符串（模 2^bits 表示，支持最小负数）

    例如 get_complement_code(-128, 8) == "10000000"。
    """
    _check_bits(bits)
    _check_value(num, bits)
    return _twos_complement_bits(num, bits)


def add_binary(bin_a, bin_b):
    """两个等长二进制字符串相加，返回(结果字符串, 最高位进位)"""
    if len(bin_a) != len(bin_b):
        raise ValueError("两个二进制数的长度必须相同")
    res = []
    carry = 0
    for i in range(len(bin_a) - 1, -1, -1):
        bit_sum = int(bin_a[i]) + int(bin_b[i]) + carry
        res.append(str(bit_sum % 2))
        carry = bit_sum // 2
    res.reverse()
    return ''.join(res), carry


def check_overflow(num_a, num_b, result_comp):
    """判断是否溢出：两个同号数相加，结果与操作数异号即为溢出。"""
    if (num_a >= 0) != (num_b >= 0):
        return False
    result_negative = result_comp[0] == '1'
    return result_negative != (num_a < 0)


def simulate_complement(a, b, op_type, bits=8):
    """核心模拟函数：展示全过程"""
    _check_bits(bits)
    _check_value(a, bits)
    _check_value(b, bits)
    if op_type not in ('+', '-'):
        raise ValueError("运算符只能是 + 或 -")

    print(f"\n{'='*40}")
    print(f"开始模拟: {a} {op_type} {b} (位宽: {bits}位)")
    print(f"{'='*40}")

    low, high = _signed_range(bits)

    # 1. 处理减法转换
    if op_type == '-':
        b = -b
        op_type = '+'
        print(f"[*] 减法转换为加法: A + (-B) = {a} + ({b})")
        if not low <= b <= high:
            print(
                f"    （注意：-B = {b} 超出 {bits} 位有符号数范围，"
                f"按模 2^{bits} 的补码运算处理）"
            )

    # 2. 打印 A 和 B 的原码、反码、补码
    print(f"\n[1] 数据 {a} 的机器数表示:")
    print(f"    原码: {_code_text(get_original_code(a, bits))}")
    print(f"    反码: {_code_text(get_inverse_code(a, bits))}")
    comp_a = get_complement_code(a, bits)
    print(f"    补码: {comp_a}")

    print(f"\n[2] 数据 {b} 的机器数表示:")
    if low <= b <= high:
        print(f"    原码: {_code_text(get_original_code(b, bits))}")
        print(f"    反码: {_code_text(get_inverse_code(b, bits))}")
        comp_b = get_complement_code(b, bits)
    else:
        # 只有 -(-128) 这类情况会走到这里：-B 超出范围，
        # 其补码按模 2^bits 计算（例如 8 位的 128 -> 10000000）。
        print("    原码: 无法表示")
        print("    反码: 无法表示")
        comp_b = _twos_complement_bits(b, bits)
    print(f"    补码: {comp_b}")

    # 3. 补码加法运算
    print(f"\n[3] 补码加法运算:")
    print(f"      {comp_a}")
    print(f"    + {comp_b}")
    print("    " + "-" * bits)
    result_comp, carry_out = add_binary(comp_a, comp_b)
    print(f"      {result_comp}  (最高位进位: {carry_out})")

    # 4. 溢出判断
    if low <= b <= high:
        is_overflow = check_overflow(a, b, result_comp)
    else:
        # 操作数 -B 超出范围时用数学结果判断是否溢出
        is_overflow = not (low <= a + b <= high)

    print(f"\n[4] 溢出判断:")
    if is_overflow:
        print("    ⚠️ 发生溢出！(同号相加，结果异号)")
        print(f"    预期结果超出了 {bits} 位有符号数的表示范围。")
    else:
        print("    ✅ 未发生溢出。")
        # 将补码转回十进制输出
        # 如果最高位是1（负数），需要减 2^bits
        res_dec = int(result_comp, 2)
        if result_comp[0] == '1':
            res_dec -= (1 << bits)
        print(f"    十进制结果: {a} + ({b}) = {res_dec}")


# 运行测试
if __name__ == '__main__':
    # 测试 1：普通加法 (10 + 20)
    simulate_complement(10, 20, '+')

    # 测试 2：普通减法 (10 - 25)
    simulate_complement(10, 25, '-')

    # 测试 3：正数溢出测试 (100 + 50)
    simulate_complement(100, 50, '+')

    # 测试 4：负数溢出测试 (-100 + -50)
    simulate_complement(-100, -50, '+')
