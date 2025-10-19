import os
import dashscope
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def test_dashscope_api():
    """
    测试DashScope API连接
    """
    # 从环境变量获取API密钥
    api_key = os.getenv('DASHSCOPE_API_KEY')
    
    if not api_key:
        print("错误: 未找到DASHSCOPE_API_KEY环境变量")
        return
    
    # 设置API密钥
    dashscope.api_key = api_key
    
    try:
        # 发送测试请求
        prompt = "你好，请简单介绍一下自己"
        print("正在发送请求到DashScope API...")
        print(f"使用的API密钥: {api_key[:8]}...{api_key[-4:]}")
        
        response = dashscope.Generation.call(
            model='qwen-plus',  # 使用qwen-plus模型
            prompt=prompt,
            max_tokens=200,
            temperature=0.7
        )
        
        # 检查响应
        if response.status_code == 200:
            print("✅ DashScope API连接成功!")
            print("🤖 模型回复:")
            print(response.output.text)
        else:
            print(f"❌ API调用失败，状态码: {response.status_code}")
            print(f"错误信息: {response.message}")
            
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")

if __name__ == "__main__":
    test_dashscope_api()