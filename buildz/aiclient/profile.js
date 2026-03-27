url: "http://127.0.0.1:11434/v1"
api_key: ollama
model: "qwen3:0.6b"
max_loop=-1
messages: [
    {
        role: system
        content: "你是一个智能助手。如果用户的问题需要和外界环境交互，就调用相应的工具，不要自己编造数据。"
    }
]
log: "./logs/aiclient_%Y%m%d_%H%M.log"
log_shows: [info,warn]
