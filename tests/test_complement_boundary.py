# -*- coding: utf-8 -*-
"""complement.py 边界与输入校验测试（配合 fix/complement-boundary 修复使用）。

放置位置：tests/test_complement_boundary.py
运行方式（仓库根目录）：
    python -m unittest discover -s tests -v
"""

import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import complement  # noqa: E402


def run_sim(a, b, op="+", bits=8):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        complement.simulate_complement(a, b, op, bits)
    return out.getvalue()


class TestMinValueCodes(unittest.TestCase):
    """8/16 位最小负数的补码，以及原码/反码的不可表示情况。"""

    def test_min_value_complement_code_8bit(self):
        self.assertEqual(complement.get_complement_code(-128, 8), "10000000")

    def test_min_value_complement_code_16bit(self):
        self.assertEqual(complement.get_complement_code(-32768, 16), "1000000000000000")

    def test_min_value_has_no_original_or_inverse_code(self):
        self.assertIsNone(complement.get_original_code(-128, 8))
        self.assertIsNone(complement.get_inverse_code(-128, 8))
        self.assertIsNone(complement.get_original_code(-32768, 16))
        self.assertIsNone(complement.get_inverse_code(-32768, 16))

    def test_boundary_values_still_work(self):
        self.assertEqual(complement.get_complement_code(127, 8), "01111111")
        self.assertEqual(complement.get_complement_code(-127, 8), "10000001")
        self.assertEqual(complement.get_complement_code(32767, 16), "0111111111111111")
        self.assertEqual(complement.get_complement_code(-32767, 16), "1000000000000001")


class TestInputValidation(unittest.TestCase):
    """位宽、取值范围、运算符的校验。"""

    def test_bit_width_must_be_8_or_16(self):
        for bad_bits in (4, 0, 7, 32):
            with self.subTest(bits=bad_bits):
                with self.assertRaises(ValueError):
                    complement.get_complement_code(1, bad_bits)
                with self.assertRaises(ValueError):
                    complement.simulate_complement(1, 2, "+", bad_bits)

    def test_value_out_of_range_raises(self):
        cases = [(128, 8), (-129, 8), (32768, 16), (-32769, 16)]
        for value, bits in cases:
            with self.subTest(value=value, bits=bits):
                with self.assertRaises(ValueError):
                    complement.get_original_code(value, bits)
                with self.assertRaises(ValueError):
                    complement.get_inverse_code(value, bits)
                with self.assertRaises(ValueError):
                    complement.get_complement_code(value, bits)
                with self.assertRaises(ValueError):
                    complement.simulate_complement(value, 0, "+", bits)

    def test_invalid_operator_raises(self):
        with self.assertRaises(ValueError):
            complement.simulate_complement(1, 2, "*", 8)

    def test_error_message_contains_range(self):
        with self.assertRaises(ValueError) as ctx:
            complement.get_complement_code(200, 8)
        message = str(ctx.exception)
        self.assertIn("范围", message)
        self.assertIn("-128", message)
        self.assertIn("127", message)


class TestSimulateBoundary(unittest.TestCase):
    """最小负数参与加减法时不再崩溃，且溢出判断正确。"""

    def test_min_plus_one_no_overflow(self):
        out = run_sim(-128, 1, "+", 8)
        self.assertIn("未发生溢出", out)
        self.assertIn("-127", out)

    def test_min_plus_one_displays_not_representable_original(self):
        out = run_sim(-128, 1, "+", 8)
        self.assertIn("原码: 无法表示", out)
        self.assertIn("反码: 无法表示", out)
        self.assertIn("补码: 10000000", out)

    def test_min_plus_negative_one_overflows(self):
        out = run_sim(-128, -1, "+", 8)
        self.assertIn("发生溢出", out)

    def test_min_minus_one_overflows(self):
        out = run_sim(-128, 1, "-", 8)
        self.assertIn("发生溢出", out)

    def test_negative_one_minus_min_is_127_no_overflow(self):
        out = run_sim(-1, -128, "-", 8)
        self.assertIn("未发生溢出", out)
        self.assertIn("= 127", out)

    def test_zero_minus_min_overflows(self):
        out = run_sim(0, -128, "-", 8)
        self.assertIn("发生溢出", out)

    def test_16bit_min_no_overflow(self):
        out = run_sim(-32768, 1, "+", 16)
        self.assertIn("未发生溢出", out)
        self.assertIn("-32767", out)

    def test_16bit_min_plus_negative_one_overflows(self):
        out = run_sim(-32768, -1, "+", 16)
        self.assertIn("发生溢出", out)


class TestHelperFunctions(unittest.TestCase):
    def test_check_overflow_min_value(self):
        res, _ = complement.add_binary("10000000", "11111111")
        self.assertTrue(complement.check_overflow(-128, -1, res))

    def test_add_binary_rejects_different_lengths(self):
        with self.assertRaises(ValueError):
            complement.add_binary("0001", "00001")


if __name__ == "__main__":
    unittest.main()
