import os
from dotenv import load_dotenv
from langchain_community.llms import Tongyi

# 加载环境变量
load_dotenv()

def get_llm():
    """
    获取通义千问LLM实例
    """
    # 从环境变量获取DashScope API密钥
    api_key = os.getenv('DASHSCOPE_API_KEY')
    
    if not api_key:
        raise ValueError("请在.env文件中设置DASHSCOPE_API_KEY")
    
    # 创建Tongyi LLM实例
    llm = Tongyi(
        dashscope_api_key=api_key,
        model_name="qwen-plus",  # 指定模型名称
        temperature=0.7,         # 设置温度参数
        max_tokens=1000          # 设置最大返回token数
    )
    
    return llm