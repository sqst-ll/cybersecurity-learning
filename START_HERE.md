# 从这里开始：今天只完成三件事

这个项目叫 **GuardLog（安全日志分析工具）**。你可以把它理解成一个会读“系统流水账”的小助手：它把可疑记录挑出来，并解释为什么值得检查。

它对应网络安全中的日志分析与安全运营方向，适合拿来学习 Python，也能逐步扩展为个人作品。暂时不需要了解所有网络安全名词。

## 1. 跑起来（约 10 分钟）

在编辑器中打开本项目文件夹，打开 PowerShell 终端，输入：

```powershell
python --version
python -m guardlog demo
```

你应该看到 `36 条事件，5 条告警`。在文件列表中找到 `artifacts/demo/report.html`，双击用浏览器打开。

展开“连续失败后登录成功”的证据，观察：谁在登录？来自哪个 IP？哪一条是成功，前面有几次失败？

这里的 IP、账户和事件都是模拟的；日志时间是固定的，便于你每次做同样的实验。报告生成时间则是实际运行时间。

## 2. 读懂一个小程序（约 20 分钟）

运行：

```powershell
python lessons/01_read_logs.py
```

打开 [第一课代码](lessons/01_read_logs.py)。先理解四件事：

1. `open()` 打开文件，`with` 帮你在结束时关闭它。
2. `for` 一行一行读，`json.loads()` 把文字变成字典。
3. `event["kind"]` 取出一条日志的类型。
4. `if` 决定统计登录事件还是 HTTP 事件。

练习：在登录事件的分支里增加 `print(event["user"])`，再次运行，确认自己能看到用户名。然后只打印登录失败的用户名。

验收：不看说明，能用自己的话解释“文件里的文字怎样变成程序可以处理的数据”。

## 3. 做出第一次可观察的修改（约 15 分钟）

打开 `config/default.json`，把 `failure_threshold` 从 `5` 改成 `7`，保存后运行：

```powershell
python -m guardlog analyze --input data/sample.jsonl --config config/default.json --output artifacts/my-first-change
```

预期结果：**36 条事件，3 条告警，高优先级 0 条**。打开新报告，与演示报告比较。

为什么？样本中的那个账户只失败了 6 次，达不到新的 7 次阈值，所以两条登录规则都不触发；HTTP 规则不受这个参数影响。

实验后把阈值改回 `5`。注意：`demo` 命令始终使用内置默认配置。修改配置文件要用 `analyze --config` 才会生效。

## 接下来怎么学

完成第一课后，打开 [第二课：按账户统计登录失败](lessons/02_count_failures.py)。代码中包含新语法注释，运行 `python lessons/02_count_failures.py`，预期看到 admin 失败 6 次、alice 失败 1 次。

再用 [第二课练习文件](lessons/02_practice.py) 自己修改：先筛选失败记录，再按用户统计，最后筛选次数至少为 5 的账户。这一课仍属于基础练习，不用立即进入完整检测规则。

第三课学习 [按阈值筛选账户](lessons/03_threshold_alerts.py)。先理解 `>=` 的比较结果，再使用 `if` 筛选达到阈值的账户。当前代码已加入筛选，运行 `python lessons/03_threshold_alerts.py`，默认阈值为 5，只输出 admin 失败 6 次的核查提示。

第四课学习 [函数定义、调用、参数和返回值](lessons/04_functions.py)。运行 `python lessons/04_functions.py`，观察函数如何接收不同数据，并通过 `return` 将阈值比较结果交回调用处。后续再将日志读取与统计步骤组织成函数。

理解返回值后，打开 [第四课实战：函数返回统计字典](lessons/04_count_with_function.py)。运行 `python lessons/04_count_with_function.py`，观察函数读取实际样本后，如何通过 `return failure_counts` 将统计字典交给调用处的 `result`。

第五课从 [处理文件找不到的情况](lessons/05_handle_errors.py) 开始。运行 `python lessons/05_handle_errors.py`，观察同一个函数先处理不存在的练习路径，再读取已有样本。先理解 `try`、`except FileNotFoundError` 和错误处理后的执行顺序。

接着打开 [第五课：定位 JSON 格式错误](lessons/05_json_errors.py)。运行 `python lessons/05_json_errors.py`，观察 `except json.JSONDecodeError` 如何报告第 2 行出错。练习样本 `data/lesson05_bad_json.jsonl` 的第 2 行故意少写一个右花括号，检查会停在这一行。理解后补上 `}` 再运行，预期三行都能解析成功。

第六课学习 [检查用户名与登录结果字段](lessons/06_validate_fields.py)。先检查 user 键是否存在、用户名是否为非空字符串，再用 `has_valid_outcome()` 检查结果字段。当前项目允许的值为 `success` 和 `failure`，两者都会通过字段校验。运行 `python lessons/06_validate_fields.py`，对照 `failure` 与 `ok` 的检查结果，再观察 `has_valid_user_and_outcome()` 如何组合两项检查。

第七课从 [主动抛出异常](lessons/07_raise_errors.py) 开始。运行 `python lessons/07_raise_errors.py`，观察 `raise ValueError("缺少 user 字段")` 如何将具体原因交给 `except ValueError as error`。检查通过时，函数返回用户名；发现字段问题时，调用处显示对应原因。

接着学习 [同时获取行号和文字](lessons/07_enumerate_lines.py)。运行 `python lessons/07_enumerate_lines.py`，观察 `enumerate(log_file, start=1)` 如何依次给出每一行的原始行号和文字，为后续报告具体错误位置做准备。

第七课的 [整合练习：逐行检查日志字段](lessons/07_check_log_fields.py) 将读取、JSON 解析、用户名与结果字段检查连接起来。运行 `python lessons/07_check_log_fields.py`，预期第 1 行通过，第 2 行提示缺少 user 字段，并停止检查。样本 `data/lesson07_bad_fields.jsonl` 的三行都是合法 JSON；在第 2 行补上 `"user":"alice",` 后再运行，三行的字段都应通过检查。该练习只使用登录日志，检查 user 和 outcome 两个字段。

第八课从 [把文字写进文件](lessons/08_write_report.py) 开始。运行 `python lessons/08_write_report.py`，再打开 `artifacts/lesson08_result.txt` 查看两行示例文字。本步先手动准备文字，学习 `open("w", encoding="utf-8")`、`write()` 和换行符 `\n`，后续再接入日志检查。注意 `"w"` 会在打开已有文件时清空原内容，每次运行都会重新写入这两行。

按 [学习路线](docs/LEARNING_PATH.md) 一阶段一阶段推进。一个阶段的任务做完、能解释，再进入下一阶段。

遇到错误时，记录“运行的命令、错误原文、自己期望发生什么”。不要急着复制整段新代码替换掉旧代码，先定位是哪一层的问题。

常见问题：

- `No module named guardlog`：终端当前目录不对。确认当前目录能看到 `guardlog` 文件夹和 `README.md`。
- `python` 无法识别：改用 `py`。此电脑已检测到 Python 3.13。
- 打不开报告：先确认命令没有报错，再找命令输出的完整文件路径。
- 修改配置后演示没变化：用 `analyze --config config/default.json`，而不是 `demo`。
- 新日志被拒绝：看报错行号，按 [日志格式](docs/LOG_FORMAT.md) 检查字段与时区。
