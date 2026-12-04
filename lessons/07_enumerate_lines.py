"""第七课，第 2 步：读取文件时同时取得行号和文字。

运行：python lessons/07_enumerate_lines.py
预期显示第 1、第 2、第 3 行的原始文本。

enumerate() 是 Python 内置函数，每次提供一组“编号、内容”。
start=1 指定从 1 开始编号，两个循环变量按位置接收这一组数据。
本步按文本显示原始行，为下一步解析日志和报告错误位置做准备。
"""

from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
log_path = project_root / "data" / "lesson05_bad_json.jsonl"  # 使用已有的三行练习样本。

with log_path.open(encoding="utf-8") as log_file:
    for line_number, line in enumerate(log_file, start=1):  # 行号交给 line_number，文字交给 line。
        if not line.strip():  # 空白行也会得到编号，这里跳过它的显示。
            continue
        print(f"第 {line_number} 行：{line.strip()}")  # 同时显示原始行号和当前行文字。
