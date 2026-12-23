import random
import unittest

from converter import convert

BASES = (2, 8, 10, 16)
DIGITS = "0123456789ABCDEF"


def to_base(n, base):
    if n == 0:
        return "0"
    sign = "-" if n < 0 else ""
    n = abs(n)
    out = []
    while n > 0:
        n, r = divmod(n, base)
        out.append(DIGITS[r])
    return sign + "".join(reversed(out))


class TestConverterBasic(unittest.TestCase):
    def test_acceptance_cases(self):
        cases = [
            ((23, 10, 2), "10111"),
            (("1A", 16, 10), "26"),
            (("777", 8, 10), "511"),
            ((255, 10, 16), "FF"),
            (("FF", 16, 2), "11111111"),
        ]
        for args, expected in cases:
            res = convert(*args)
            self.assertIsNone(res["error"], f"{args} 出错: {res['error']}")
            self.assertEqual(res["result"], expected, f"{args}")

    def test_zero(self):
        res = convert(0, 10, 2)
        self.assertEqual(res["result"], "0")
        self.assertIsNone(res["error"])

    def test_negative_values(self):
        self.assertEqual(convert(-23, 10, 2)["result"], "-10111")
        self.assertEqual(convert("-FF", 16, 10)["result"], "-255")

    def test_accepts_int_and_str(self):
        self.assertEqual(convert(23, 10, 2)["result"], convert("23", 10, 2)["result"])

    def test_large_number(self):
        self.assertEqual(convert(2 ** 100, 10, 16)["result"], "1" + "0" * 25)

    def test_all_base_pairs(self):
        numbers = (0, 1, 7, 8, 15, 16, 23, 255, -1, -23, -255)
        for n in numbers:
            for src in BASES:
                for dst in BASES:
                    text = to_base(n, src)
                    expected = to_base(n, dst)
                    res = convert(text, src, dst)
                    self.assertIsNone(res["error"], f"{text} {src}->{dst}")
                    self.assertEqual(res["result"], expected, f"{text} {src}->{dst}")

    def test_same_base_returns_input(self):
        res = convert(23, 10, 10)
        self.assertEqual(res["result"], "23")
        self.assertIn("不需要转换", "\n".join(res["steps"]))

    def test_hex_letters_are_uppercase(self):
        self.assertEqual(convert("ff", 16, 16)["result"], "FF")
        self.assertEqual(convert(255, 10, 16)["result"], "FF")


class TestConverterSteps(unittest.TestCase):
    def test_result_shape(self):
        res = convert(23, 10, 2)
        self.assertEqual(set(res.keys()), {"result", "steps", "error"})
        self.assertIsInstance(res["steps"], list)
        self.assertTrue(all(isinstance(s, str) for s in res["steps"]))

    def test_division_steps_for_dec_to_bin(self):
        text = "\n".join(convert(23, 10, 2)["steps"])
        self.assertIn("23 ÷ 2 = 11 余 1", text)
        self.assertIn("11 ÷ 2 =  5 余 1", text)
        self.assertIn(" 5 ÷ 2 =  2 余 1", text)
        self.assertIn("自下而上读取余数", text)
        self.assertIn("(10111)₂", text)

    def test_weight_expansion_steps(self):
        text = "\n".join(convert("1A", 16, 10)["steps"])
        self.assertIn("按权展开", text)
        self.assertIn("1×16¹", text)
        self.assertIn("= 26", text)

    def test_hex_remainder_annotated(self):
        text = "\n".join(convert(255, 10, 16)["steps"])
        self.assertIn("15(F)", text)
        self.assertIn("(FF)₁₆", text)

    def test_zero_note(self):
        text = "\n".join(convert(0, 10, 2)["steps"])
        self.assertIn("0 在任何进制下都是 0", text)

    def test_negative_note(self):
        text = "\n".join(convert(-23, 10, 2)["steps"])
        self.assertIn("原数是负数", text)
        self.assertIn("加上负号", text)

    def test_two_step_conversion(self):
        text = "\n".join(convert(255, 16, 2)["steps"])
        self.assertIn("第 2 步", text)


class TestConverterErrors(unittest.TestCase):
    def test_invalid_digit(self):
        res = convert("abc", 10, 2)
        self.assertIsNone(res["result"])
        self.assertEqual(res["steps"], [])
        self.assertIn("合法数字", res["error"])

    def test_binary_digit_out_of_range(self):
        res = convert("102", 2, 10)
        self.assertIsNone(res["result"])
        self.assertIn("合法数字", res["error"])

    def test_unsupported_bases(self):
        self.assertIn("源进制", convert(10, 7, 2)["error"])
        self.assertIn("目标进制", convert(10, 10, 7)["error"])

    def test_empty_input(self):
        self.assertIn("不能为空", convert("", 10, 2)["error"])

    def test_only_sign(self):
        res = convert("-", 10, 2)
        self.assertIsNone(res["result"])
        self.assertIsNotNone(res["error"])

    def test_float_input_is_rejected_gracefully(self):
        res = convert(1.5, 10, 2)
        self.assertIsNone(res["result"])
        self.assertIsNotNone(res["error"])


class TestConverterCrossValidation(unittest.TestCase):
    def test_random_numbers_against_python(self):
        rng = random.Random(20261124)
        for _ in range(200):
            n = rng.randint(0, 100000)
            for src in BASES:
                for dst in BASES:
                    text = to_base(n, src)
                    expected = to_base(n, dst)
                    res = convert(text, src, dst)
                    self.assertIsNone(res["error"])
                    self.assertEqual(res["result"], expected)
                    if n:
                        neg = convert("-" + text, src, dst)
                        self.assertEqual(neg["result"], "-" + expected)


if __name__ == "__main__":
    unittest.main()
