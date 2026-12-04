"""第五课，第 2 步：定位日志中的 JSON 格式错误。

运行：python lessons/05_json_errors.py
输入来自 data/lesson05_bad_json.jsonl，一共三行。
第 2 行末尾故意少写了右花括号 }，用来观察 JSONDecodeError。
预期第 1 行解析成功，第 2 行报告格式错误，随后停止检查这个文件。

本步骤检查每行的 JSON 语法；字段的业务含义在后续步骤中检查。
line_number 统计原文件行号，空白行也占一个行号。
"""

import json
from pathlib import Path


def check_json_lines(log_path):  # 接收文件路径，检查其中每一行 JSON 的语法。
    line_number = 0  # 行号计数器，从 0 开始。
    try:
        with log_path.open(encoding="utf-8") as log_file:
            for line in log_file:
                line_number += 1  # 每读一行就加 1，记录它在原文件中的位置。
                if not line.strip():  # 空白行仍占行号，但跳过 JSON 解析。
                    continue
                event = json.loads(line)  # JSON 写法有误时，这里会产生 JSONDecodeError。
                print(f"第 {line_number} 行解析成功：{event}")  # 显示这一行解析出的数据。
        print("文件中所有非空行都已成功解析。")  # 只有正常读完整个文件时，才会执行到这里。
    except FileNotFoundError:  # 处理文件或目录找不到的情况。
        print(f"找不到日志文件：{log_path}")
    except json.JSONDecodeError:  # 处理 json 模块定义的 JSON 格式异常。
        print(f"第 {line_number} 行 JSON 格式错误，请检查这一行。本次文件检查已停止。")


project_root = Path(__file__).resolve().parent.parent
log_path = project_root / "data" / "lesson05_bad_json.jsonl"  # 故意含有格式错误的练习样本。

check_json_lines(log_path)  # 调用函数，观察程序在出错后进入哪个 except。
print("本次检查结束。")  # 函数处理完异常后，程序继续执行这里。
