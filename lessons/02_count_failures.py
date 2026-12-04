"""第二课：筛选登录失败记录，并按用户名统计失败次数。

第一课回答：一共有多少条登录失败？
第二课回答：哪些账户登录失败？每个账户失败了几次？

运行：python lessons/02_count_failures.py
固定样本的预期结果：admin 失败 6 次，alice 失败 1 次。

本课新知识：空字典 {}、变量作为字典的键、not in、items()。
建议每次只理解一个新知识；路径、打开文件和逐行解析与第一课相同。
这里统计整个文件的次数，没有时间窗口，不能据此确认发生了攻击。
"""

import json  # JSON 解析工具，和第一课相同。
from pathlib import Path  # 路径工具，和第一课相同。


project_root = Path(__file__).resolve().parent.parent  # 当前文件向上两层是项目根目录。
log_path = project_root / "data" / "sample.jsonl"  # 定位固定模拟日志，不创建或修改文件。

failure_counts = {}  # 新知识 1：创建空字典；之后用“用户名: 失败次数”保存统计结果。

with log_path.open(encoding="utf-8") as log_file:  # 打开文件，用 UTF-8 读取，结束时自动关闭。
    for line in log_file:  # 每次读取一行文字。
        if not line.strip():  # 如果是空白行……
            continue  # 跳过它，开始读取下一行。
        event = json.loads(line)  # 将 JSON 文字转换成事件字典。

        if event["kind"] == "auth":  # 先确认是登录事件，HTTP 事件不进入这个分支。
            if event["outcome"] == "failure":  # 再确认登录失败，成功事件不计入。
                user = event["user"]  # 取出这条日志的用户名，例如 "admin"。
                src_ip = event["src_ip"]  # 取出来源 IP，方便显示失败记录。

                if user not in failure_counts:  # 新知识 2：这个用户名还不是字典中的键。
                    failure_counts[user] = 0  # 给首次出现的用户建立计数，初始值为 0。
                failure_counts[user] += 1  # 新知识 3：给当前用户的失败次数加 1。
                print(f"登录失败：用户 {user}，来源 IP {src_ip}")  # 每次失败输出一行。

# 退出文件读取循环后，字典会保存最终统计：{"admin": 6, "alice": 1}。
# event 是一条日志的字典；failure_counts 是多条日志累计得到的统计字典，作用不同。
print("\n各账户登录失败次数：")  # \n 表示换行，先空一行，再显示统计标题。
for user, count in failure_counts.items():  # 新知识 4：依次取出每一组“用户名、次数”。
    print(f"{user}：{count} 次")  # user 和 count 分别接住这一组的键和值。

# 复习示例：user 变量的值是 "admin" 时，failure_counts[user] 就是 failure_counts["admin"]。
# failure_counts[user] 中的 user 没加引号，因为需要用变量的值作为键，而不是固定文字 "user"。
# 当前示例假设输入符合项目格式；严格的错误检查将在后续学习 parser.py 时介绍。
