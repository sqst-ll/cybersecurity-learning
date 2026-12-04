"""第五课，第 1 步：处理日志文件找不到的情况。

运行：python lessons/05_handle_errors.py
程序依次尝试两个路径。
data/missing_for_lesson_05.jsonl 是故意指定的不存在路径，用来观察错误处理。
data/sample.jsonl 是已有的模拟日志，预期读取到 36 个非空行。

本步先学习 try 和 except，观察发生指定错误后程序的执行顺序。
后续再将错误处理接入日志解析和失败次数统计。
"""

from pathlib import Path


def show_line_count(log_path):  # 用同一个函数尝试读取不同路径，并显示非空行数。
    try:  # 先执行下面缩进的代码；如果发生异常，就寻找匹配的 except。
        line_count = 0  # 计数器，每次调用时从 0 开始。
        with log_path.open(encoding="utf-8") as log_file:  # 文件不存在时，这里会产生异常。
            for line in log_file:  # 打开成功后，逐行读取。
                if not line.strip():  # 跳过空白行。
                    continue
                line_count += 1  # 统计读取到的非空行。
        print(f"读取成功，共 {line_count} 个非空行。")  # 正常读完后显示结果。
    except FileNotFoundError:  # 捕获 Python 内置的“文件找不到”异常类型。
        print(f"找不到日志文件：{log_path}")  # 用提示说明本次读取遇到的问题。


project_root = Path(__file__).resolve().parent.parent
missing_path = project_root / "data" / "missing_for_lesson_05.jsonl"  # 故意用于错误实验的路径。
sample_path = project_root / "data" / "sample.jsonl"  # 真实存在的项目样本路径。

show_line_count(missing_path)  # 第一次调用：进入 except，显示文件找不到的提示。
show_line_count(sample_path)  # 第二次调用：正常读取样本并显示非空行数。
print("两次读取尝试已结束。")  # 错误已被处理，程序可以继续执行到这里。
