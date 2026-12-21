# -*- coding: utf-8 -*-
"""converter.py 单元测试：进制转换步骤演示器。

运行方式（在仓库根目录执行）：
    python -m unittest discover -s tests -v
"""

import random
import sys
import unittest
from pathlib import Path

# 让测试无论从仓库根目录还是 tests/ 目录运行，都能导入项目模块
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import converter  # noqa: E402


def to_base(n, base):
    """参考实现：把整数 n 写成 base 进制字符串（用于交叉验证）。"""
    if n == 0:
        return "0"
    digits = "0123456789ABCDEF"
    sign = "-" if n < 0 else ""
    n = abs(n)
    out = []
    while n:
        n, r = divmod(n, base)
        out.append(digits[r])
    return sign + "".join(reversed(out))


class TestConverterBasic(unittest.TestCase):
    """常规转换与四种进制互转。"""

    def assert_ok(self, value, src, dst, expected):
        out = converter.convert(value, src, dst)
        self.assertIsNone(out["error"], f"不应报错：{out['error']}")
        self.assertEqual(expected, out["result"])

    def test_acceptance_cases_from_requirements(self):
        """需求文档 7.1 的验收用例。"""
        self.assert_ok(23, 10, 2, "10111")
        self.assert_ok(0, 10, 2, "0")
        self.assert_ok(-23, 10, 2, "-10111")
        self.assert_ok(255, 10, 16, "FF")
        self.assert_ok("777", 8, 10, "511")

    def test_all_base_pairs(self):
        """2/8/10/16 两两互转，共 16 种组合。"""
        table = [
            (23, 10, 10, "23"),
            (23, 10, 2, "10111"),
            (23, 10, 8, "27"),
            (23, 10, 16, "17"),
            ("10111", 2, 10, "23"),
            ("10111", 2, 8, "27"),
            ("10111", 2, 16, "17"),
            ("27", 8, 10, "23"),
            ("27", 8, 2, "10111"),
            ("27", 8, 16, "17"),
            ("17", 16, 10, "23"),
            ("17", 16, 2, "10111"),
            ("17", 16, 8, "27"),
        ]
        for value, src, dst, expected in table:
            with self.subTest(value=value, src=src, dst=dst):
                self.assert_ok(value, src, dst, expected)

    def test_hex_letters_are_uppercase_in_result(self):
        self.assert_ok("ff", 16, 10, "255")
        self.assert_ok(255, 10, 16, "FF")
        self.assert_ok("1a", 16, 2, "11010")

    def test_negative_values(self):
        self.assert_ok(-23, 10, 2, "-10111")
        self.assert_ok(-255, 10, 16, "-FF")
        self.assert_ok("-1A", 16, 10, "-26")
        self.assert_ok("-777", 8, 10, "-511")

    def test_zero(self):
        for src, dst in ((10, 2), (10, 8), (10, 16), (2, 16), (16, 10), (8, 8)):
            with self.subTest(src=src, dst=dst):
                self.assert_ok(0, src, dst, "0")

    def test_same_base_returns_input(self):
        out = converter.convert(23, 10, 10)
        self.assertEqual("23", out["result"])
        self.assertIn("不需要转换", " ".join(out["steps"]))
        # 同进制时十六进制统一成大写
        self.assertEqual("FF", converter.convert("ff", 16, 16)["result"])

    def test_accepts_int_and_str(self):
        self.assert_ok(23, 10, 2, "10111")
        self.assert_ok("23", 10, 2, "10111")
        self.assert_ok("+23", 10, 2, "10111")
        self.assert_ok("  1A  ", 16, 10, "26")

    def test_large_number(self):
        self.assert_ok("FFFFFFFF", 16, 2, "1" * 32)
        self.assert_ok("1" * 32, 2, 16, "FFFFFFFF")


class TestConverterSteps(unittest.TestCase):
    """步骤演示：输出必须包含可读的中间算式。"""

    def test_return_shape(self):
        out = converter.convert(23, 10, 2)
        self.assertEqual({"result", "steps", "error"}, set(out.keys()))
        self.assertIsInstance(out["steps"], list)
        self.assertTrue(all(isinstance(line, str) for line in out["steps"]))

    def test_division_steps_for_dec_to_bin(self):
        out = converter.convert(23, 10, 2)
        text = "\n".join(out["steps"])
        self.assertIn("23 ÷ 2 = 11 余 1", text)
        self.assertIn("11 ÷ 2 =  5 余 1", text)
        self.assertIn("自下而上读取余数", text)
        self.assertIn("10111", text)

    def test_weight_expansion_steps_for_base_to_dec(self):
        out = converter.convert("1A", 16, 10)
        text = "\n".join(out["steps"])
        self.assertIn("按权展开", text)
        self.assertIn("1×16¹", text)
        self.assertIn("= 26", text)

    def test_hex_remainder_is_annotated_with_letter(self):
        out = converter.convert(255, 10, 16)
        text = "\n".join(out["steps"])
        self.assertIn("15(F)", text)

    def test_zero_note(self):
        out = converter.convert(0, 10, 2)
        self.assertIn("0 在任何进制下都是 0", " ".join(out["steps"]))

    def test_negative_note(self):
        out = converter.convert(-23, 10, 2)
        self.assertIn("负数", " ".join(out["steps"]))
        self.assertIn("-10111", " ".join(out["steps"]))

    def test_two_step_conversion_has_step_2(self):
        """8 进制转 16 进制要走「先转十进制、再除基取余」两步。"""
        out = converter.convert("377", 8, 16)
        text = "\n".join(out["steps"])
        self.assertIn("第 1 步", text)
        self.assertIn("第 2 步", text)
        self.assertEqual("FF", out["result"])


class TestConverterErrors(unittest.TestCase):
    """非法输入应当返回中文提示，而不是抛出异常。"""

    def assert_error(self, value, src, dst, keyword):
        out = converter.convert(value, src, dst)
        self.assertIsNone(out["result"])
        self.assertIsInstance(out["error"], str)
        self.assertIn(keyword, out["error"])
        self.assertEqual([], out["steps"])

    def test_invalid_digit(self):
        self.assert_error("abc", 10, 2, "合法数字")
        self.assert_error("102", 2, 10, "合法数字")
        self.assert_error("8", 8, 10, "合法数字")
        self.assert_error("G", 16, 2, "合法数字")

    def test_empty_input(self):
        self.assert_error("", 10, 2, "不能为空")
        self.assert_error("   ", 10, 2, "不能为空")

    def test_only_sign(self):
        self.assert_error("-", 10, 2, "请输入整数")
        self.assert_error("+", 10, 2, "请输入整数")

    def test_unsupported_bases(self):
        self.assert_error(10, 10, 7, "目标进制")
        self.assert_error(10, 7, 2, "源进制")
        self.assert_error(10, 0, 2, "源进制")
        self.assert_error(10, 10, 3, "目标进制")
        self.assert_error(10, "x", 2, "进制必须")

    def test_float_input_is_rejected_gracefully(self):
        self.assert_error(1.5, 10, 2, "合法数字")

    def test_no_exception_for_weird_input(self):
        for value in ("abc", "", "-", "1.5", "0x1A"):
            with self.subTest(value=value):
                out = converter.convert(value, 10, 2)
                self.assertIsNone(out["result"])
                self.assertIsNotNone(out["error"])


class TestConverterCrossValidation(unittest.TestCase):
    """随机交叉验证：结果必须与 Python 内置换算一致。"""

    def test_random_numbers_against_python(self):
        rng = random.Random(20261124)  # 固定种子，保证可复现
        bases = (2, 8, 10, 16)
        for _ in range(300):
            n = rng.randint(0, 100000)
            for src in bases:
                src_text = to_base(n, src)
                for dst in bases:
                    expected = to_base(n, dst)
                    with self.subTest(n=n, src=src, dst=dst):
                        out = converter.convert(src_text, src, dst)
                        self.assertIsNone(out["error"])
                        self.assertEqual(expected, out["result"])
                    if n:
                        neg_out = converter.convert("-" + src_text, src, dst)
                        self.assertIsNone(neg_out["error"])
                        self.assertEqual("-" + expected, neg_out["result"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
