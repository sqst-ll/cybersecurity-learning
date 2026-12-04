"""第四课实战：让函数读取日志并返回统计字典。

运行：python lessons/04_count_with_function.py
预期输出：{'admin': 6, 'alice': 1}

输入数据来自已有的 data/sample.jsonl，函数内沿用第二课的读取和计数步骤。
先看函数定义，再看最下面的调用，最后观察 return 如何把整个字典交给 result。
"""

import json
from pathlib import Path


def count_failures(log_path):  # 参数 log_path 接收调用时传入的日志文件路径对象。
    failure_counts = {}  # 每次调用函数时，先创建本次统计使用的空字典。
    with log_path.open(encoding="utf-8") as log_file:  # 按路径打开已有的日志文件。
        for line in log_file:  # 逐行读取并处理。
            if not line.strip():  # 跳过空白行。
                continue
            event = json.loads(line)  # 将当前日志转换成字典。
            if event["kind"] == "auth":  # 筛选登录事件。
                if event["outcome"] == "failure":  # 筛选登录失败。
                    user = event["user"]  # 取出本条日志的用户名。
                    if user not in failure_counts:  # 为新出现的失败账户建立计数。
                        failure_counts[user] = 0
                    failure_counts[user] += 1  # 累计当前账户的失败次数。
    return failure_counts  # 与 with 对齐，等文件读完并关闭后，将完整统计字典返回。


project_root = Path(__file__).resolve().parent.parent
log_path = project_root / "data" / "sample.jsonl"

result = count_failures(log_path)  # 传入路径，调用函数，用 result 接收返回的统计字典。
print(result)  # 显示函数读取实际样本后得到的结果。
