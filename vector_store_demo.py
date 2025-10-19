import os
import faiss
import numpy as np
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

# 加载环境变量
load_dotenv()

def create_vector_store():
    """
    创建向量存储演示
    """
    print("=== 向量存储创建演示 ===")
    
    # 检查文档目录
    if not os.path.exists("sample_documents"):
        print("   文档目录不存在，请先创建文档")
        return None
    
    if not os.listdir("sample_documents"):
        print("   文档目录为空，请添加文档")
        return None
    
    try:
        # 1. 加载文档
        print("\n1. 加载文档:")
        txt_loader = DirectoryLoader(
            "sample_documents/",
            glob="*.txt",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"}
        )
        documents = txt_loader.load()
        print(f"   成功加载 {len(documents)} 个文档")
        
        # 2. 分割文档
        print("\n2. 分割文档:")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=30,
            separators=["\n\n", "\n", "。", "！", "？", " ", ""]
        )
        splits = text_splitter.split_documents(documents)
        print(f"   分割成 {len(splits)} 个文本块")
        
        # 3. 创建向量存储
        print("\n3. 创建向量存储:")
        # 使用HuggingFace embeddings (替代TongyiEmbeddings，避免依赖问题)
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        
        # 创建FAISS向量存储
        vector_store = FAISS.from_documents(splits, embeddings)
        print("   成功创建FAISS向量存储")
        
        return vector_store, embeddings
        
    except Exception as e:
        print(f"   创建向量存储失败: {e}")
        return None, None

def semantic_search_demo(vector_store, embeddings):
    """
    语义搜索演示
    """
    if not vector_store or not embeddings:
        print("   向量存储未初始化，无法进行语义搜索演示")
        return
    
    print("\n=== 语义搜索演示 ===")
    
    # 示例查询
    queries = [
        "什么是SQL？",
        "如何创建数据库表？",
        "数据库设计原则",
        "SQL的SELECT语句怎么用？"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n查询 {i}: {query}")
        try:
            # 执行相似性搜索
            results = vector_store.similarity_search(query, k=3)
            
            print("   搜索结果:")
            for j, doc in enumerate(results, 1):
                print(f"   结果 {j}:")
                print(f"     内容: {doc.page_content[:100]}...")
                print(f"     来源: {doc.metadata.get('source', 'Unknown')}")
                print(f"     长度: {len(doc.page_content)} 字符")
        except Exception as e:
            print(f"   搜索失败: {e}")

def main():
    """
    主函数
    """
    print("向量存储和语义搜索演示")
    print("=" * 40)
    
    # 创建向量存储
    vector_store, embeddings = create_vector_store()
    
    # 执行语义搜索演示
    semantic_search_demo(vector_store, embeddings)
    
    print("\n" + "=" * 40)
    print("向量存储和语义搜索演示完成")

if __name__ == "__main__":
    main()