"""第六课，第 3 步：检查用户名与登录结果字段。

运行：python lessons/06_validate_fields.py
先检查用户名，再检查 outcome 是否符合项目约定。

本步骤直接在代码中准备练习字典，代表 json.loads() 解析后的登录记录。
has_user_key(event) 的参数是字典，返回值表示 user 这个键是否存在。
has_valid_user(event) 要求传入字典，具有 user 键，且用户名为非空字符串。
空字符串、纯空白字符串和数字用户名，都应返回 False。
has_valid_outcome(event) 要求 outcome 为字符串，且值为 success 或 failure。
允许值用列表保存，not in 可以检查一个值是否不在该列表中。
has_valid_user_and_outcome(event) 依次检查上述两个字段。
这些函数的返回值表示字段是否符合规则，failure 也是允许的结果值。
"""


def has_user_key(event):  # 接收一条登录事件字典，检查 user 键是否存在。
    if "user" not in event:  # 检查固定的键名 "user"，这里有引号，表示字符串。
        return False  # 缺少这个键，返回“没有 user 键”。
    return True  # 执行到这里，说明这个键存在。


def has_valid_user(event):  # 检查传入记录中的用户名是否符合当前约定。
    if not isinstance(event, dict):  # isinstance() 判断类型；dict 表示字典类型。
        return False  # 传入的数据应当是一条字典记录。
    if not has_user_key(event):  # 调用之前学过的函数，检查 user 键。
        return False
    user = event["user"]  # 键存在后，再取出它对应的值。
    if not isinstance(user, str):  # str 表示字符串类型；数字等类型在这里不符合要求。
        return False
    if not user.strip():  # 去掉首尾空白后，没有内容就说明用户名为空白。
        return False
    return True  # 以上检查都通过，用户名是非空字符串。


def has_valid_outcome(event):  # 检查登录结果字段是否符合项目约定。
    if not isinstance(event, dict):  # 先确认传入记录是字典。
        return False
    if "outcome" not in event:  # 在字典中用 not in 检查键是否缺少。
        return False
    outcome = event["outcome"]  # 取出这个键对应的实际值。
    if not isinstance(outcome, str):  # 登录结果应当是字符串。
        return False
    allowed_outcomes = ["success", "failure"]  # 列表保存当前项目允许的两个值。
    if outcome not in allowed_outcomes:  # 在列表中用 not in 检查这个值是否缺少。
        return False
    return True  # success 和 failure 都符合字段规则。


def has_valid_user_and_outcome(event):  # 组合两个字段的校验结果。
    if not has_valid_user(event):  # 用户名校验不通过时，提前返回 False。
        return False
    if not has_valid_outcome(event):  # 再检查登录结果字段。
        return False
    return True  # 两个字段的检查都通过。


event_with_user = {"kind": "auth", "user": "admin", "outcome": "failure"}  # 手动准备的练习记录。
event_without_user = {"kind": "auth", "outcome": "failure"}  # 第二条记录故意缺少 user 键。

result = has_user_key(event_with_user)  # 将第一条字典传入函数，接收 True。
print(f"第一条记录是否有 user 键：{result}")

result = has_user_key(event_without_user)  # 将第二条字典传入同一个函数，接收 False。
print(f"第二条记录是否有 user 键：{result}")

result = has_valid_user(event_with_user)  # 检查正常记录中的用户名。
print(f"正常用户名有效：{result}")

result = has_valid_user(event_without_user)  # 缺少 user 键，提前返回 False。
print(f"缺少 user 键时用户名有效：{result}")

event_with_empty_user = {"kind": "auth", "user": "", "outcome": "failure"}
key_exists = has_user_key(event_with_empty_user)  # 空值情况下，这个键仍然存在。
result = has_valid_user(event_with_empty_user)  # 值为空字符串，校验返回 False。
print(f"空用户名：键存在={key_exists}，用户名有效={result}")

event_with_spaces = {"kind": "auth", "user": "   ", "outcome": "failure"}
result = has_valid_user(event_with_spaces)  # 纯空白经过 strip() 后，变成空字符串。
print(f"纯空白用户名有效：{result}")

event_with_number = {"kind": "auth", "user": 123, "outcome": "failure"}
result = has_valid_user(event_with_number)  # 数字不是字符串，在类型检查处返回 False。
print(f"数字用户名有效：{result}")

result = has_valid_outcome(event_with_user)  # failure 在允许列表中，字段校验通过。
print(f"outcome 为 failure 时符合约定：{result}")

event_with_other_outcome = {"kind": "auth", "user": "admin", "outcome": "ok"}  # 对照用的第二条记录。
result = has_valid_outcome(event_with_other_outcome)  # ok 不在我们项目的允许列表中。
print(f"outcome 为 ok 时符合约定：{result}")

result = has_valid_user_and_outcome(event_with_user)  # 组合校验两个字段。
print(f"第一条记录的 user 和 outcome 都符合规则：{result}")

result = has_valid_user_and_outcome(event_with_other_outcome)  # 用户名正确，但结果值未通过检查。
print(f"第二条记录的 user 和 outcome 都符合规则：{result}")
