"""第二课的观察步骤：先只读取、解析和打印日志。

运行：python lessons/02_inspect_events.py
观察每条字典中 kind 的值，以及不同事件包含哪些字段。
这些字段和值来自日志本身；json.loads() 负责解析，尚未执行事件分类或统计。
"""

import json
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
log_path = project_root / "data" / "sample.jsonl"

with log_path.open(encoding="utf-8") as log_file:
    for line in log_file:
        if not line.strip():
            continue
        event = json.loads(line)  # 先把这一行 JSON 文字转换成字典。
        print(event)  # 把刚得到的字典显示在终端，观察原本就有的字段和值。
