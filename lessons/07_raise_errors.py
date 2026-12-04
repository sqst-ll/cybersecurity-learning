"""第七课，第 1 步：主动抛出带原因的异常。

运行：python lessons/07_raise_errors.py
本步的输入是代码中手动准备的字典，故意缺少 user 字段。
预期输出“字段检查失败：缺少 user 字段”，随后显示“本次检查结束。”。

require_user(event) 在检查通过时返回用户名，发现问题时通过 raise 抛出 ValueError。
except ValueError as error 接住异常对象，打印其中的具体说明。
理解这个过程后，再将它接入逐行读取，并给错误加上原始行号。
"""


def require_user(event):  # 检查用户名，正常时返回字符串；遇到问题时抛出异常。
    if not isinstance(event, dict):
        raise ValueError("每条日志必须是字典")  # raise 主动产生异常，后面的文字说明原因。
    if "user" not in event:
        raise ValueError("缺少 user 字段")  # ValueError 是 Python 内置的异常类型。
    user = event["user"]
    if not isinstance(user, str):
        raise ValueError("user 必须是字符串")
    if not user.strip():
        raise ValueError("user 不能为空或只包含空白")
    return user  # 所有检查通过时，才把用户名交回调用处。


event = {"kind": "auth", "outcome": "failure"}  # 故意缺少 user 的练习数据。

try:
    username = require_user(event)  # 调用函数；遇到 raise 时会转到匹配的 except。
    print(f"检查通过，用户名：{username}")  # 函数正常返回用户名时，才会执行到这里。
except ValueError as error:  # as error 用变量 error 接住本次异常对象。
    print(f"字段检查失败：{error}")  # 将创建异常时写入的原因显示出来。

print("本次检查结束。")  # 异常被处理后，继续执行。
