"""第四课，第 3 步：用 return 将结果交回调用处。

运行：python lessons/04_functions.py
预期输出一个标题、两条账户统计，以及最后一行 True。

定义函数时，括号中的参数用于接收调用时传入的数据。
show_failure_count(user, count) 使用传入的数据，直接显示一条统计结果。
reaches_threshold(count, threshold) 使用 return 返回次数与阈值的比较结果。
调用处的用户名、次数和阈值是我们手动写入的练习数据。
理解返回值后，再将日志读取与统计步骤组织成函数。
"""


def show_title():  # def 用来定义函数；show_title 是我们起的函数名；冒号后是函数体。
    print("登录失败分析")  # 缩进在函数体里的代码，在调用这个函数时执行。


def show_failure_count(user, count):  # 定义两个参数，按位置接收用户名和失败次数。
    print(f"{user}：登录失败 {count} 次")  # 使用本次调用传入的值输出结果。


def reaches_threshold(count, threshold):  # 接收失败次数和阈值。
    return count >= threshold  # 计算比较结果，将 True 或 False 交回调用处，并结束本次调用。


show_title()  # 调用标题函数，输出一行标题。
show_failure_count("admin", 6)  # 本次调用让 user 接收 "admin"，count 接收 6。
show_failure_count("alice", 1)  # 再次调用同一个函数，这次传入另一组数据。

result = reaches_threshold(6, 5)  # 手动传入 6 和 5，接收函数返回的 True，保存到变量 result。
print(result)  # 把 result 保存的判断结果显示到终端。
