"""第三课：按阈值筛选需要核查的账户。

运行：python lessons/03_threshold_alerts.py
前半部分沿用第二课，读取 sample.jsonl 并按用户名累计登录失败次数。
本课新知识是 threshold 变量、>= 比较运算，以及用 if 筛选输出。

threshold 表示阈值，也就是我们指定的次数界限。
>= 表示“大于或等于”，比较后得到 True（真）或 False（假）。
默认阈值为 5，固定样本中 admin 为 6 次，会输出需要核查的提示。
alice 为 1 次，比较结果为 False，因此跳过提示。

学习时先用 print(count >= threshold) 观察真假，再把同一个条件交给 if。
当前文件已使用 if，仅输出达到阈值的账户。
这里比较的是整份日志中的累计次数，达到阈值表示需要进一步核查。
"""

import json  # 解析每一行 JSON 文字。
from pathlib import Path  # 定位日志文件。


project_root = Path(__file__).resolve().parent.parent  # 找到项目根目录。
log_path = project_root / "data" / "sample.jsonl"  # 指向已有的模拟日志文件。

failure_counts = {}  # 保存统计结果，键是用户名，值是登录失败次数。
threshold = 5  # 新知识：用变量保存阈值，之后用它与失败次数比较。

with log_path.open(encoding="utf-8") as log_file:  # 打开文件，结束时自动关闭。
    for line in log_file:  # 逐行读取。
        if not line.strip():  # 判断是否为空白行。
            continue  # 空白行直接跳过，进入下一轮循环。
        event = json.loads(line)  # event 保存当前这一条日志的字典。
        if event["kind"] == "auth":  # 先筛选登录事件。
            if event["outcome"] == "failure":  # 再筛选登录失败。
                user = event["user"]  # 取出当前记录中的用户名。
                if user not in failure_counts:  # 首次遇到这个失败账户时……
                    failure_counts[user] = 0  # 先建立从 0 开始的计数。
                failure_counts[user] += 1  # 给这个账户的失败次数加 1。

print(f"当前阈值：{threshold} 次")  # 显示本次比较使用的次数界限。
for user, count in failure_counts.items():  # 依次取出用户名（键）和失败次数（值）。
    if count >= threshold:  # 条件为 True 时，执行下面缩进的提示代码。
        print(f"需要核查：{user}，登录失败 {count} 次")  # 显示达到阈值的账户与次数。
