import os
from typing import Dict, List, Any
from dotenv import load_dotenv

# LangChain核心模块
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Tongyi
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.chains.sql_database.query import create_sql_query_chain
from langchain.memory import ConversationBufferMemory
from langchain.agents import create_sql_agent, AgentExecutor
from langchain.agents.agent_types import AgentType

# 数据库连接
import mysql.connector

# 加载环境变量
load_dotenv()

class LangChainDBQA:
    def __init__(self):
        """
        初始化LangChain数据库问答系统
        """
        self.db = None
        self.llm = None
        self.memory = ConversationBufferMemory(memory_key="chat_history")
        self.sql_chain = None
        self.sql_agent = None
        
    def setup_database(self):
        """
        设置数据库连接 - LangChain Data Connection模块
        """
        try:
            # 使用LangChain的SQLDatabase工具连接数据库
            db_uri = f"mysql+mysqlconnector://{os.getenv('DB_USER', 'root')}:{os.getenv('DB_PASSWORD', 'root')}@{os.getenv('DB_HOST', 'localhost')}/{os.getenv('DB_NAME', 'renren_fast')}"
            self.db = SQLDatabase.from_uri(db_uri)
            print("✅ 数据库连接成功")
            return True
        except Exception as e:
            print(f"❌ 数据库连接失败: {e}")
            return False
    
    def setup_llm(self):
        """
        设置大语言模型 - LangChain Model I/O模块
        """
        try:
            # 使用通义千问模型
            self.llm = Tongyi(
                dashscope_api_key=os.getenv('DASHSCOPE_API_KEY'),
                model_name="qwen-plus"
            )
            print("✅ 大语言模型设置成功")
            return True
        except Exception as e:
            print(f"❌ 大语言模型设置失败: {e}")
            return False
    
    def demonstrate_model_io(self):
        """
        演示LangChain Model I/O模块
        """
        print("\n=== Model I/O 模块演示 ===")
        
        # 创建提示模板
        template = """
        你是一个数据库专家。请回答以下问题：
        {question}
        
        数据库信息：
        {schema}
        """
        
        prompt = PromptTemplate.from_template(template)
        
        # 创建处理链 - LangChain Chains模块
        chain = (
            RunnableParallel({
                "question": RunnablePassthrough(),
                "schema": lambda _: self.db.get_table_info() if self.db else "无法获取数据库信息"
            })
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        # 执行链
        question = "数据库里有哪些表？"
        result = chain.invoke(question)
        print(f"问题: {question}")
        print(f"回答: {result}")
    
    def demonstrate_sql_chain(self):
        """
        演示SQL查询链 - LangChain Chains模块的应用
        """
        print("\n=== SQL Chain 演示 ===")
        
        if not self.db or not self.llm:
            print("❌ 数据库或模型未初始化")
            return
        
        # 创建SQL查询链
        self.sql_chain = create_sql_query_chain(self.llm, self.db)
        
        # 测试查询
        question = "employees表中有多少条记录？"
        sql_query = self.sql_chain.invoke({"question": question})
        print(f"问题: {question}")
        print(f"生成的SQL: {sql_query}")
        
        # 执行查询
        try:
            result = self.db.run(sql_query)
            print(f"查询结果: {result}")
        except Exception as e:
            print(f"执行查询时出错: {e}")
    
    def demonstrate_memory(self):
        """
        演示记忆模块 - LangChain Memory模块
        """
        print("\n=== Memory 模块演示 ===")
        
        # 添加对话历史
        self.memory.save_context({"input": "你好"}, {"output": "你好！我是数据库助手。"})
        self.memory.save_context({"input": "数据库里有什么表？"}, {"output": "数据库中有employees表等多张表。"})
        
        # 查看记忆
        context = self.memory.load_memory_variables({})
        print("对话历史:")
        print(context)
    
    def demonstrate_agent(self):
        """
        演示代理模块 - LangChain Agents模块
        """
        print("\n=== Agent 模块演示 ===")
        
        if not self.db or not self.llm:
            print("❌ 数据库或模型未初始化")
            return
        
        try:
            # 创建SQL代理工具包
            toolkit = SQLDatabaseToolkit(db=self.db, llm=self.llm)
            
            # 创建SQL代理
            self.sql_agent = create_sql_agent(
                llm=self.llm,
                toolkit=toolkit,
                agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                verbose=True
            )
            
            # 使用代理回答问题
            question = "employees表中薪资最高的员工是谁？"
            print(f"问题: {question}")
            result = self.sql_agent.invoke({"input": question})
            print(f"回答: {result}")
            
        except Exception as e:
            print(f"创建或运行代理时出错: {e}")
    
    def interactive_qa(self):
        """
        交互式问答
        """
        print("\n=== 交互式问答 ===")
        print("输入 'quit' 退出")
        print("支持的问题类型：")
        print("1. 查询数据库结构")
        print("2. 执行数据库查询")
        print("3. 数据分析问题")
        
        if not self.sql_agent:
            print("❌ SQL代理未初始化")
            return
        
        while True:
            question = input("\n请输入您的问题: ").strip()
            
            if question.lower() == 'quit':
                print("👋 再见！")
                break
                
            if not question:
                continue
                
            try:
                print("🤖 正在处理您的问题...")
                result = self.sql_agent.invoke({"input": question})
                print(f"回答: {result['output']}")
            except Exception as e:
                print(f"❌ 处理问题时出错: {e}")

def main():
    """
    主函数
    """
    print("LangChain数据库问答系统演示")
    print("=" * 40)
    
    # 创建系统实例
    qa_system = LangChainDBQA()
    
    # 设置数据库和模型
    if not qa_system.setup_database() or not qa_system.setup_llm():
        print("❌ 系统初始化失败")
        return
    
    # 演示LangChain各模块
    qa_system.demonstrate_model_io()    # Model I/O模块
    qa_system.demonstrate_sql_chain()   # Chains模块
    qa_system.demonstrate_memory()      # Memory模块
    qa_system.demonstrate_agent()       # Agents模块
    
    # 进入交互模式
    qa_system.interactive_qa()

if __name__ == "__main__":
    main()