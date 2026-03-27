from openai import OpenAI
# from . import tools
import json, os
from buildz import args as argx, xf, fz, log as logz
from .tool import ToolsManager
conf_args = r"""
[url, api_key, model]
{
    p:profile
    profile:profile_path
    m:model
    md: model
    a:api
    api:api_key
    u:url
    h:help
    t:tools_folder
    l:log
}
[h, help]
"""
dp = os.path.dirname(__file__)
default_fp=os.path.join(dp, "profile.js")
class Client:
    def build(self, conf, log=None):
        url = conf.get("url")
        api_key = conf.get("api_key")
        self.model = conf.get("model")
        client = OpenAI(
            base_url=url,
            api_key=api_key
        )
        messages = conf.get("messages", [])
        self.max_loop=conf.get("max_loop", -1)
        self.client = client
        self.messages = messages
        tl_dp = conf.get("tools_folder", None)
        self.tools = ToolsManager(tl_dp)
        self.tools.scan()
        if log is None:
            log_fp = conf.get("log")
            log_shows = conf.get("log_shows")
            log = logz.simple(log_fp, shows=log_shows)
        self.log = log("client")
    def deal(self, s):
        self.messages.append({"role": "user", "content": s})
        cnt = self.max_loop
        while cnt!=0:
            cnt=cnt-1
            # 1. 调用模型
            p_tools = self.tools.out()
            self.log.debug(f"chat with {self.model}, msg: {self.messages}, tools: {p_tools}")
            response = self.client.chat.completions.create(
                model=self.model, # 确保远程服务器上有这个模型
                messages=self.messages,
                tools=p_tools,
                tool_choice="auto" # 让模型自动决定是否需要调用工具
            )
            choice = response.choices[0]
            message = choice.message
            self.messages.append(message)
            # 2. 检查是否有工具调用
            if message.tool_calls:
                # 模型决定调用工具
                self.messages.append(message) # 将模型的请求（包含 tool_calls）加入历史
                # 遍历所有被调用的工具 (模型可能一次调用多个)
                for tool_call in message.tool_calls:
                    func_name = tool_call.function.name
                    # 参数字符串转字典
                    func_args = json.loads(tool_call.function.arguments)
                    # 执行本地函数
                    self.log.info(f"[系统] 执行指令: {func_name}(**{func_args})")
                    result = self.tools.call(func_name, func_args)
                    # 将执行结果反馈给模型
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })
                # 循环继续，将结果发给模型，让它生成最终回答
                self.log.info("[系统] 工具执行完毕，正在请求模型生成最终回答...")
                continue
            else:
                # 没有工具调用，直接输出最终回答
                return message.content
        return f"超过最大调用次数限制({self.max_loop})，未得出答案"
    def main(self):
        while True:
            user_query = input("请输入指令(exit或quit退出): ").strip()
            if not user_query:
                continue
            if user_query.lower() in ['exit', 'quit']:
                break
            if user_query[:3]=='fp:':
                user_query = fz.read(user_query[3:].strip()).decode("utf-8")
            out = self.deal(user_query)
            self.log.info(f"AI: {out}")

def test(argv=None):
    args = xf.loads(conf_args)
    fetch = argx.Fetch(*args)
    #self.log.info(f"fetch: {fetch.des()}")
    maps = fetch(argv)
    fp = maps.get("profile_path", default_fp)
    conf = xf.loadf(fp)
    conf.update(maps)
    log_fp = conf.get("log")
    log_shows = conf.get("log_shows")
    log = logz.simple(log_fp, shows=log_shows)
    if conf.get("help", False):
        self.log.debug(f"args: {fetch.des()}")
        exit(0)
    log.debug(f"conf: {conf}")
    cli = Client()
    cli.build(conf, log)
    cli.main()

if __name__=="__main__":
    test()


'''
python -m buildz.aiclient.client -u http://172.17.0.1:11434/v1

python3 -m buildz.aiclient.client -u http://172.17.0.1:11434/v1 -m qwen3:8b
'''
