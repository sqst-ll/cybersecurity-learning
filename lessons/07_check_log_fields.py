"""第七课，第 3 步：整合逐行读取、JSON 解析和字段检查。

运行：python lessons/07_check_log_fields.py
输入：data/lesson07_bad_fields.jsonl，三条模拟的登录日志。
三行的 JSON 写法都正确，但第 2 行故意缺少 user 键。
预期：第 1 行通过；第 2 行报告缺少 user 字段；第 3 行不再检查。

本步只检查 user 和 outcome 字段，不检查时间、IP 或事件类型。
字段检查通过表示数据符合规则；outcome 为 failure 也能通过检查。
try 包住整个循环，因此第一次出错后会停止本次文件检查。
"""

import json
from pathlib import Path


def require_user(event):  # 沿用上一小节的检查，通过时返回用户名。
    if not isinstance(event, dict):
        raise ValueError("每条日志必须是字典")
    if "user" not in event:
        raise ValueError("缺少 user 字段")
    user = event["user"]
    if not isinstance(user, str):
        raise ValueError("user 必须是字符串")
    if not user.strip():
        raise ValueError("user 不能为空或只包含空白")
    return user


def require_outcome(event):  # 将第六课的结果字段检查改为抛出具体异常。
    if not isinstance(event, dict):
        raise ValueError("每条日志必须是字典")
    if "outcome" not in event:
        raise ValueError("缺少 outcome 字段")
    outcome = event["outcome"]
    if not isinstance(outcome, str):
        raise ValueError("outcome 必须是字符串")
    allowed_outcomes = ["success", "failure"]
    if outcome not in allowed_outcomes:
        raise ValueError("outcome 必须是 success 或 failure")
    return outcome


def check_log_fields(log_path):  # 接收日志路径，连接读取、解析和字段检查。
    try:
        with log_path.open(encoding="utf-8") as log_file:
            for line_number, line in enumerate(log_file, start=1):
                if not line.strip():  # 跳过空白行，保留原文件的行号。
                    continue
                event = json.loads(line)  # 第一步：把当前行的 JSON 文字转成 Python 数据。
                username = require_user(event)  # 第二步：检查用户名，失败时抛出异常。
                outcome = require_outcome(event)  # 第三步：检查登录结果字段。
                print(f"第 {line_number} 行检查通过：用户名={username}，登录结果={outcome}")
        print("所有非空行的 user 和 outcome 字段检查通过。")  # 正常读完整个文件后才执行。
    except FileNotFoundError:
        print(f"找不到日志文件：{log_path}")
    except json.JSONDecodeError:  # JSONDecodeError 也属于 ValueError，要先处理这种具体异常。
        print(f"第 {line_number} 行：JSON 格式错误。本次文件检查已停止。")
    except ValueError as error:  # 接住字段检查抛出的异常，用同一行的行号报告原因。
        print(f"第 {line_number} 行：{error}。本次文件检查已停止。")


project_root = Path(__file__).resolve().parent.parent
log_path = project_root / "data" / "lesson07_bad_fields.jsonl"

check_log_fields(log_path)  # 把文件路径交给整合后的检查函数。
print("本次检查结束。")  # 函数处理完异常后，主程序继续执行。
