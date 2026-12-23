# -*- coding: utf-8 -*-
# ui.py - 命令行界面
from converter import convert
from complement import simulate_complement


class UI:
    def show_menu(self):
        print("===== 进制转换与补码运算系统 =====")
        print("1. 进制转换")
        print("2. 补码加减法")
        print("0. 退出")

    def convert_flow(self):
        try:
            num = input("请输入数值: ")
            src_base = int(input("请输入原进制(2/8/10/16): "))
            dst_base = int(input("请输入目标进制(2/8/10/16): "))
            if src_base not in (2, 8, 10, 16) or dst_base not in (2, 8, 10, 16):
                print("进制只能是 2/8/10/16")
                return

            out = convert(num, src_base, dst_base)
            if out["error"]:
                print(out["error"])
            else:
                for line in out["steps"]:
                    print(line)
                print("转换结果：", out["result"])
        except ValueError:
            print("输入格式错误，请重新输入")

    def complement_flow(self):
        try:
            a = input("请输入第一个数: ")
            b = input("请输入第二个数: ")
            op = input("请输入运算符(+/-): ")
            if op not in ("+", "-"):
                print("运算符只能是 + 或 -")
                return

            bit_width = input("请输入位宽(8/16，直接回车默认8): ").strip()
            bits = 8 if bit_width == "" else int(bit_width)
            if bits not in (8, 16):
                print("位宽只能是 8 或 16")
                return

            a = int(a)
            b = int(b)
        except ValueError:
            print("输入格式错误，请重新输入")
            return

        try:
            simulate_complement(a, b, op, bits)
        except ValueError as exc:
            print(f"输入有误：{exc}")

    def run(self):
        while True:
            self.show_menu()
            choice = input("请选择功能: ")
            if choice == "1":
                self.convert_flow()
            elif choice == "2":
                self.complement_flow()
            elif choice == "0":
                print("再见!")
                break
            else:
                print("无效选择，请重试")


if __name__ == "__main__":
    UI().run()
