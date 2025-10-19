import os
import mysql.connector
import numpy as np
from dotenv import load_dotenv
from langchain_community.llms import Tongyi
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_core.embeddings import Embeddings
from typing import List

# 加载环境变量
load_dotenv()

class SimpleEmbeddings(Embeddings):
    """简单的文本嵌入类，避免需要下载预训练模型"""
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """将文档列表转换为向量表示"""
        embeddings = []
        for text in texts:
            vector = self._text_to_vector(text)
            embeddings.append(vector)
        return embeddings
    
    def embed_query(self, text: str) -> List[float]:
        """将查询文本转换为向量表示"""
        return self._text_to_vector(text)
    
    def _text_to_vector(self, text: str) -> List[float]:
        """将单个文本转换为向量"""
        # 基于文本特征创建简单向量
        features = [
            len(text),                           # 文本长度
            len(text.split()),                   # 单词数
            len(set(text)),                      # 唯一字符数
            sum(1 for c in text if c.isalpha()), # 字母数
            sum(1 for c in text if c.isdigit()), # 数字数
            sum(1 for c in text if c.isspace()), # 空格数
        ]
        
        # 归一化向量
        norm = np.linalg.norm(features)
        if norm > 0:
            normalized_features = [f/norm for f in features]
        else:
            normalized_features = [0.0] * len(features)
            
        return normalized_features

class IntegratedDatabaseQA:
    def __init__(self):
        # 初始化数据库连接
        self.db_config = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'user': os.getenv('DB_USER', 'root'),
            'password': os.getenv('DB_PASSWORD', ''),
            'database': os.getenv('DB_NAME', 'test_db')
        }
        
        # 初始化大语言模型
        self.llm = Tongyi(
            model_name="qwen-plus",
            dashscope_api_key=os.getenv('DASHSCOPE_API_KEY'),
            temperature=0.7
        )
        
        # 初始化向量存储
        self.vector_store = self._create_vector_store()
    
    def _create_vector_store(self):
        """创建向量存储"""
        try:
            # 检查文档目录
            if not os.path.exists("sample_documents") or not os.listdir("sample_documents"):
                print("未找到文档，创建空的向量存储")
                # 创建空的向量存储
                embeddings = SimpleEmbeddings()
                vector_store = FAISS.from_texts([""], embeddings)
                return vector_store
            
            # 加载文档
            txt_loader = DirectoryLoader(
                "sample_documents/",
                glob="*.txt",
                loader_cls=TextLoader,
                loader_kwargs={"encoding": "utf-8"}
            )
            documents = txt_loader.load()
            
            # 分割文档
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=300,
                chunk_overlap=30,
                separators=["\n\n", "\n", "。", "！", "？", " ", ""]
            )
            splits = text_splitter.split_documents(documents)
            
            # 创建向量存储
            embeddings = SimpleEmbeddings()
            vector_store = FAISS.from_documents(splits, embeddings)
            
            print("向量存储创建成功")
            return vector_store
            
        except Exception as e:
            print(f"创建向量存储失败: {e}")
            # 创建空的向量存储作为后备
            embeddings = SimpleEmbeddings()
            return FAISS.from_texts([""], embeddings)
    
    def query_database(self, query):
        """查询数据库结构信息"""
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            
            # 获取所有表名
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            table_info = []
            for (table_name,) in tables:
                # 获取表结构
                cursor.execute(f"DESCRIBE {table_name}")
                columns = cursor.fetchall()
                
                columns_info = [f"{col[0]} ({col[1]})" for col in columns]
                table_info.append(f"表名: {table_name}\n字段: {', '.join(columns_info)}")
            
            cursor.close()
            connection.close()
            
            return "\n\n".join(table_info)
            
        except Exception as e:
            return f"数据库查询失败: {e}"
    
    def answer_question(self, question):
        """回答问题（结合数据库和文档信息）"""
        print(f"问题: {question}")
        
        # 首先检查是否是数据库相关问题
        db_keywords = ['表', '字段', '数据库', 'table', 'column', 'database', '结构', '查询', 'SELECT', 'insert', 'update', 'delete']
        is_db_question = any(keyword in question.lower() for keyword in db_keywords)
        
        if is_db_question:
            # 数据库相关问题
            db_info = self.query_database(question)
            template = """
            你是一个数据库专家助手。根据以下数据库结构信息回答用户问题。
            
            数据库结构:
            {db_info}
            
            用户问题: {question}
            
            请用中文回答，提供准确且详细的解释。
            """
            
            prompt = PromptTemplate.from_template(template)
            chain = prompt | self.llm
            response = chain.invoke({"db_info": db_info, "question": question})
            return response
        else:
            # 文档相关问题，使用向量存储进行相似性搜索
            try:
                # 使用向量存储进行相似性搜索
                docs = self.vector_store.similarity_search(question, k=3)
                
                # 构造上下文
                context = "\n\n".join([doc.page_content for doc in docs])
                
                # 构造提示词
                template = """
                你是一个数据库和SQL专家助手。请基于以下文档内容回答用户问题。
                
                文档内容:
                {context}
                
                用户问题: {question}
                
                请用中文回答，提供准确且详细的解释。如果文档内容与问题无关，请说明无法基于提供的文档回答该问题。
                """
                
                prompt = PromptTemplate.from_template(template)
                chain = prompt | self.llm
                response = chain.invoke({"context": context, "question": question})
                return response
                
            except Exception as e:
                return f"问答处理失败: {e}"
    
    def interactive_qa(self):
        """交互式问答"""
        print("集成数据库问答系统")
        print("=" * 40)
        print("本系统可以回答两类问题：")
        print("1. 数据库结构相关问题（如表结构、字段信息等）")
        print("2. 数据库知识相关问题（如SQL语法、数据库设计等）")
        print("输入 '退出' 或 'quit' 结束对话")
        print("-" * 40)
        
        while True:
            question = input("\n请输入您的问题: ").strip()
            
            if question.lower() in ['退出', 'quit', 'exit']:
                print("感谢使用！")
                break
            
            if not question:
                continue
            
            answer = self.answer_question(question)
            print(f"\n回答: {answer}")

def main():
    qa_system = IntegratedDatabaseQA()
    qa_system.interactive_qa()

if __name__ == "__main__":
    main()