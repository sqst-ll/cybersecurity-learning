"""第二课练习：先独立筛选失败记录，再尝试按用户名统计。

运行：python lessons/02_practice.py
这份起始程序可以直接运行，会输出 7 条失败用户名，最后显示总失败次数 7。

按顺序完成，每做一个练习就运行一次：
1. 在打印用户名的位置，增加来源 IP 的输出。IP 保存在 event["src_ip"]。
2. 增加一个空字典，按用户名分别统计失败次数，预期 admin 6 次、alice 1 次。
3. 在统计结束后，仅输出失败次数至少为 5 的账户，预期只有 admin。

练习 3 需要用到 >=，表示“大于或等于”，例如 count >= 5。
参考答案与新语法解释见同目录的 02_count_failures.py，建议自己尝试后再对照。
这里统计的是整份模拟文件，达到次数不等同于确认暴力破解。
"""

import json
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
log_path = project_root / "data" / "sample.jsonl"

failure_count = 0  # 第一课的总计数器；练习 2 要另外增加按用户统计的字典。

with log_path.open(encoding="utf-8") as log_file:
    for line in log_file:
        if not line.strip():
            continue
        event = json.loads(line)
        if event["kind"] == "auth":
            if event["outcome"] == "failure":
                failure_count += 1
                print(event["user"])  # 练习 1：从这里开始修改。

print(f"登录失败总数：{failure_count} 次")
# 练习 2、3：在这里输出你统计的账户与失败次数。
