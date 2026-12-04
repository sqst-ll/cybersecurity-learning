"""第八课，第 1 步：把文字写进文件。

运行：python lessons/08_write_report.py
输出：artifacts/lesson08_result.txt，使用 UTF-8 保存两行示例文字。

本步手动准备检查结果文字，不读取日志，也不执行字段检查。
先理解文件写入，后续再接入上一课的日志检查函数。
"w" 表示写入模式：文件不存在时创建，已存在时先清空原内容。
write() 把字符串写入文件；字符串里的 \n 表示换行。
"""

from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
output_dir = project_root / "artifacts"
output_dir.mkdir(exist_ok=True)  # 创建输出文件夹；已经存在时不报错。
report_path = output_dir / "lesson08_result.txt"  # 这是输出文件的路径。

with report_path.open("w", encoding="utf-8") as report_file:  # 以写入模式打开文件。
    report_file.write("第 1 行检查通过：用户名=admin，登录结果=failure\n")  # 写入第一行示例文字并换行。
    report_file.write("第 2 行：缺少 user 字段。本次文件检查已停止。\n")  # 继续写在上一行之后。

print(f"结果已保存到：{report_path}")  # 离开 with 后文件已经关闭，这里只在终端显示保存位置。
