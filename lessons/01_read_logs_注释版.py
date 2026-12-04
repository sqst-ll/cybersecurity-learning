"""第一课：先学会读取和统计日志，再学习完整检测规则。"""

import json  # 导入 Python 自带的 json 模块，用来把 JSON 文字转换成字典等数据。
from pathlib import Path  # 从 pathlib 模块导入 Path 类，用来创建和操作路径对象。


# __file__ 表示当前代码文件的路径；Path(__file__) 把它转换成路径对象。
# .resolve() 取得绝对路径，不会读取或创建文件，也不保证文件存在。
# .parent 是上一级目录；这里第一次得到 lessons，第二次得到“我的第一个项目”。
# project_root 是自己起的变量名；Python 不会根据这个名字自动识别项目根目录。
project_root = Path(__file__).resolve().parent.parent  # 用 = 将右边计算出的路径赋值给变量。
# data 是已有的文件夹，sample.jsonl 是其中已有的模拟日志文件，都是创建项目时准备的。
log_path = project_root / "data" / "sample.jsonl"  # Path 对象用 / 拼接路径；这里只保存文件位置。

auth_count = 0  # 登录事件计数器：尚未统计，所以初始值为 0。
http_count = 0  # HTTP 访问事件计数器：初始值为 0。
failure_count = 0  # 登录失败计数器：初始值为 0。

# open() 打开 sample.jsonl，默认用于读取；不会弹出窗口。
# encoding="utf-8" 指定按 UTF-8 规则把文件数据读成文字，不会改变原文件的编码。
# as log_file 用变量接住打开的文件对象；log_path 是路径，log_file 是已打开的文件对象。
with log_path.open(encoding="utf-8") as log_file:  # with 会在退出这个缩进块时自动关闭文件。
    for line in log_file:  # 每次读一行文字到变量 line；处理后再读下一行，直到文件结束。
        if not line.strip():  # strip() 返回去掉首尾空白的文字；为空时，not 使条件成立。
            continue  # 空白行不再处理，直接进入下一次循环；非空行则继续执行下面的解析。
        event = json.loads(line)  # 把这一行 JSON 字符串解析成字典，赋值给变量 event。
        if event["kind"] == "auth":  # kind 表示事件类型；== 判断是否为 auth（登录事件）。
            auth_count += 1  # 登录总数加 1；等同于 auth_count = auth_count + 1。
            if event["outcome"] == "failure":  # outcome 表示登录结果；此处判断是否失败。
                failure_count += 1  # 失败数加 1；登录失败同时计入登录总数和失败数。
        elif event["kind"] == "http":  # 前面的 auth 条件不成立时，再检查是否为 HTTP 访问。
            http_count += 1  # HTTP 访问事件总数加 1。

# 下面没有缩进，表示已经离开 with 和 for；文件读完并关闭后，再输出最终统计。
print(f"登录事件：{auth_count} 条")  # f 字符串会把花括号中的变量值放进文字，再由 print 输出。
print(f"HTTP 事件：{http_count} 条")  # 输出 HTTP 访问事件总数。
print(f"登录失败：{failure_count} 条")  # 输出登录失败总数。
print("下一步：试着只打印登录失败事件中的用户名。")  # 输出练习提示。
