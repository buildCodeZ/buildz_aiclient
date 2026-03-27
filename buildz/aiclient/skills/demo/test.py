
def weather(city, unit="celsius"):
    # 模拟 API 返回
    return f"{city} 的天气晴朗，温度是 25°{unit[0].upper()}."

def search(user_id):
        if user_id == "1001":
            return "用户找到: 张三 (VIP 会员)"
        else:
            return "未找到该用户"

pass
