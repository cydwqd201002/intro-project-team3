# 文件名: complement.py
# 功能: 模拟 CPU 的补码加减法，展示原码、反码、补码的转换过程及溢出判断。
# 作者: 樊浩然（团队第三组）

def get_original_code(num, bits=8):
    """获取原码字符串 (最高位为符号位，0正1负)"""
    if num >= 0:
        bin_str = bin(num)[2:].zfill(bits - 1)
        return '0' + bin_str
    else:
        # 处理负数，取绝对值再转二进制
        bin_str = bin(abs(num))[2:].zfill(bits - 1)
        return '1' + bin_str

def get_inverse_code(num, bits=8):
    """获取反码字符串 (正数同原码，负数符号位不变，其余取反)"""
    orig = get_original_code(num, bits)
    if num >= 0:
        return orig
    else:
        # 符号位不变，数值位取反
        inverse = ''.join(['0' if c == '1' else '1' for c in orig[1:]])
        return '1' + inverse

def get_complement_code(num, bits=8):
    """获取补码字符串 (正数同原码，负数反码 + 1)"""
    if num >= 0:
        return get_original_code(num, bits)
    else:
        inverse = get_inverse_code(num, bits)
        # 二进制加法实现 + 1
        comp = list(inverse)
        carry = 1
        for i in range(len(comp) - 1, -1, -1):
            if comp[i] == '1' and carry == 1:
                comp[i] = '0'
                carry = 1
            elif comp[i] == '0' and carry == 1:
                comp[i] = '1'
                carry = 0
        return ''.join(comp)

def add_binary(bin_a, bin_b):
    """两个二进制字符串相加，返回(结果字符串, 最高位进位)"""
    res = []
    carry = 0
    for i in range(len(bin_a) - 1, -1, -1):
        bit_sum = int(bin_a[i]) + int(bin_b[i]) + carry
        res.append(str(bit_sum % 2))
        carry = bit_sum // 2
    res.reverse()
    return ''.join(res), carry

def check_overflow(num_a, num_b, result_comp):
    """判断是否溢出：同号相加，结果异号即为溢出"""
    # 检查符号位是否相同
    if (num_a >= 0 and num_b >= 0) or (num_a < 0 and num_b < 0):
        if result_comp[0] != get_original_code(num_a)[0]:
            return True
    return False

def simulate_complement(a, b, op_type, bits=8):
    """核心模拟函数：展示全过程"""
    print(f"\n{'='*40}")
    print(f"开始模拟: {a} {op_type} {b} (位宽: {bits}位)")
    print(f"{'='*40}")

    # 1. 处理减法转换
    if op_type == '-':
        b = -b
        op_type = '+'
        print(f"[*] 减法转换为加法: A + (-B) = {a} + ({b})")

    # 2. 打印 A 和 B 的原码、反码、补码
    print(f"\n[1] 数据 {a} 的机器数表示:")
    print(f"    原码: {get_original_code(a, bits)}")
    print(f"    反码: {get_inverse_code(a, bits)}")
    comp_a = get_complement_code(a, bits)
    print(f"    补码: {comp_a}")

    print(f"\n[2] 数据 {b} 的机器数表示:")
    print(f"    原码: {get_original_code(b, bits)}")
    print(f"    反码: {get_inverse_code(b, bits)}")
    comp_b = get_complement_code(b, bits)
    print(f"    补码: {comp_b}")

    # 3. 补码加法运算
    print(f"\n[3] 补码加法运算:")
    print(f"      {comp_a}")
    print(f"    + {comp_b}")
    print("    " + "-" * bits)
    result_comp, carry_out = add_binary(comp_a, comp_b)
    print(f"      {result_comp}  (最高位进位: {carry_out})")

    # 4. 溢出判断
    is_overflow = check_overflow(a, b, result_comp)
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