# -*- coding: utf-8 -*-
"""ui.py 命令行界面冒烟测试。

放置位置：tests/test_ui.py
说明：如果当前分支还没有 ui.py（例如 ui.py 的 PR 尚未合并），这组测试会自动跳过；
合并 ui.py 后重新运行即可自动生效。
"""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    import ui
except ImportError:  # ui.py 尚未合并到当前分支
    ui = None


def run_ui(inputs):
    """按顺序喂给 input() 指定的输入，返回程序打印的全部文字。"""
    out = io.StringIO()
    with mock.patch("builtins.input", side_effect=inputs), \
            contextlib.redirect_stdout(out):
        ui.UI().run()
    return out.getvalue()


@unittest.skipIf(ui is None, "ui.py 尚未合并到当前分支，跳过界面测试")
class TestUI(unittest.TestCase):
    def test_menu_and_exit(self):
        out = run_ui(["0"])
        self.assertIn("进制转换与补码运算系统", out)
        self.assertIn("再见!", out)

    def test_convert_23_to_binary_shows_steps(self):
        out = run_ui(["1", "23", "10", "2", "0"])
        self.assertIn("23 ÷ 2 = 11 余 1", out)
        self.assertIn("10111", out)

    def test_convert_invalid_input_shows_error_and_continues(self):
        out = run_ui(["1", "abc", "10", "2", "0"])
        self.assertIn("合法数字", out)
        self.assertIn("再见!", out)

    def test_complement_add_no_overflow(self):
        out = run_ui(["2", "10", "20", "+", "", "0"])
        self.assertIn("未发生溢出", out)
        self.assertIn("30", out)

    def test_complement_out_of_range_does_not_crash(self):
        # 旧实现会在 -128/200 等越界输入上抛 IndexError；
        # 修复后界面应给出提示并回到菜单，而不是终止程序。
        out = run_ui(["2", "200", "1", "+", "8", "0"])
        self.assertIn("再见!", out)

    def test_invalid_menu_choice(self):
        out = run_ui(["9", "0"])
        self.assertIn("无效选择", out)
        self.assertIn("再见!", out)


if __name__ == "__main__":
    unittest.main()
