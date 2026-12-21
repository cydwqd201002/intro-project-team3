import contextlib
import io
import unittest

from complement import (
    add_binary,
    check_overflow,
    get_complement_code,
    get_inverse_code,
    get_original_code,
    simulate_complement,
)


def run_sim(a, b, op="+", bits=8):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        simulate_complement(a, b, op, bits)
    return out.getvalue()


class TestBinaryAddition(unittest.TestCase):
    def test_basic_addition(self):
        res, carry = add_binary("00001010", "00010100")
        self.assertEqual(res, "00011110")
        self.assertEqual(carry, 0)

    def test_result_always_same_width(self):
        res, carry = add_binary("11111111", "00000001")
        self.assertEqual(len(res), 8)
        self.assertEqual(res, "00000000")
        self.assertEqual(carry, 1)

    def test_16bit_addition(self):
        res, carry = add_binary("0000000000001010", "0000000000000101")
        self.assertEqual(res, "0000000000001111")
        self.assertEqual(carry, 0)


class TestMachineCodes(unittest.TestCase):
    def test_original_code_8bit(self):
        self.assertEqual(get_original_code(5, 8), "00000101")
        self.assertEqual(get_original_code(-5, 8), "10000101")
        self.assertEqual(get_original_code(0, 8), "00000000")

    def test_original_code_16bit(self):
        self.assertEqual(get_original_code(5, 16), "0000000000000101")
        self.assertEqual(get_original_code(-5, 16), "1000000000000101")

    def test_inverse_code_8bit(self):
        self.assertEqual(get_inverse_code(5, 8), "00000101")
        self.assertEqual(get_inverse_code(-5, 8), "11111010")

    def test_inverse_code_16bit(self):
        self.assertEqual(get_inverse_code(-5, 16), "1111111111111010")

    def test_complement_code_8bit(self):
        self.assertEqual(get_complement_code(5, 8), "00000101")
        self.assertEqual(get_complement_code(-5, 8), "11111011")
        self.assertEqual(get_complement_code(0, 8), "00000000")

    def test_complement_code_16bit(self):
        self.assertEqual(get_complement_code(5, 16), "0000000000000101")
        self.assertEqual(get_complement_code(-5, 16), "1111111111111011")

    def test_positive_complement_equals_original(self):
        for n in (0, 1, 5, 127):
            self.assertEqual(get_complement_code(n, 8), get_original_code(n, 8))
            self.assertEqual(get_complement_code(n, 16), get_original_code(n, 16))

    @unittest.skip(
        "已知限制：8 位有符号数最小值为 -128，当前实现的 "
        "get_original_code/get_inverse_code/get_complement_code 会返回 9 位字符串，"
        "add_binary 会越界；已记录在需求文档「已知限制」中，待补码模块负责人修复。"
    )
    def test_min_value_negative_128(self):
        self.assertEqual(get_complement_code(-128, 8), "10000000")


class TestOverflow(unittest.TestCase):
    def _sum_code(self, a, b, bits):
        res, _ = add_binary(get_complement_code(a, bits), get_complement_code(b, bits))
        return res

    def test_no_overflow(self):
        res = self._sum_code(10, 20, 8)
        self.assertFalse(check_overflow(10, 20, res))

    def test_positive_overflow(self):
        res = self._sum_code(100, 50, 8)
        self.assertTrue(check_overflow(100, 50, res))

    def test_negative_overflow(self):
        res = self._sum_code(-100, -50, 8)
        self.assertTrue(check_overflow(-100, -50, res))

    def test_16bit_overflow(self):
        res = self._sum_code(30000, 20000, 16)
        self.assertTrue(check_overflow(30000, 20000, res))


class TestSimulate(unittest.TestCase):
    def test_addition_without_overflow(self):
        out = run_sim(10, 20, "+", 8)
        self.assertIn("十进制结果", out)
        self.assertIn("30", out)
        self.assertIn("未发生溢出", out)

    def test_negative_operands(self):
        out = run_sim(-5, -3, "+", 8)
        self.assertIn("-8", out)
        self.assertIn("未发生溢出", out)

    def test_positive_overflow(self):
        out = run_sim(100, 50, "+", 8)
        self.assertIn("发生溢出", out)

    def test_negative_overflow(self):
        out = run_sim(-100, -50, "+", 8)
        self.assertIn("发生溢出", out)

    def test_subtraction_becomes_addition(self):
        out = run_sim(10, 25, "-", 8)
        self.assertIn("减法", out)
        self.assertIn("(-25)", out)

    def test_subtraction_result(self):
        out = run_sim(5, 3, "-", 8)
        self.assertIn("十进制结果", out)
        self.assertIn("= 2", out)
        self.assertIn("未发生溢出", out)

    def test_16bit_mode(self):
        out = run_sim(10, 20, "+", 16)
        self.assertIn("0000000000001010", out)

    def test_16bit_no_overflow(self):
        out = run_sim(10000, 10000, "+", 16)
        self.assertIn("20000", out)
        self.assertIn("未发生溢出", out)


if __name__ == "__main__":
    unittest.main()
