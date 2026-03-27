{
  @fc=skills.demo.test.weather
  @folder="../.."
  name=weather
  "description": "获取指定城市的当前天气情况",
  parameters: {
    type: object
    "properties": {
      "city": {
         "type": "string",
        "description": "城市名称，例如 '北京', 'Shanghai'"
      },
      "unit": {
        "type": "string",
        "enum": ["celsius", "fahrenheit"],
        "description": "温度单位"
      }
    },
    "required": ["city"]
  }
}
{
  @fc=skills.demo.test.search
  "name": "search_database",
  "description": "在内部数据库中搜索用户信息",
  "parameters": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "用户的唯一标识 ID"
      }
    },
    "required": ["user_id"]
  }
}
