import os
import nltk
from dotenv import load_dotenv
from langchain_community.document_loaders import (
    TextLoader,
    UnstructuredMarkdownLoader,
    DirectoryLoader
)
from langchain_core.documents import Document

# 加载环境变量
load_dotenv()

def load_documents():
    """
    使用Document Loaders加载各种格式的文档
    """
    print("=== 文档加载演示 ===")
    
    # 检查文档目录是否存在
    if not os.path.exists("sample_documents"):
        print("   文档目录不存在，创建示例文档目录")
        os.makedirs("sample_documents", exist_ok=True)
        print("   请先创建一些示例文档再运行此程序")
        return []
    
    # 检查目录是否为空
    if not os.listdir("sample_documents"):
        print("   文档目录为空，请添加一些文档文件")
        return []
    
    all_documents = []
    
    # 1. 加载文本文件（如果存在）
    print("\n1. 加载文本文件:")
    try:
        txt_files = [f for f in os.listdir("sample_documents") if f.endswith(".txt")]
        if txt_files:
            txt_loader = DirectoryLoader(
                "sample_documents/",
                glob="*.txt",
                loader_cls=TextLoader,
                loader_kwargs={"encoding": "utf-8"}
            )
            txt_documents = txt_loader.load()
            print(f"   成功加载 {len(txt_documents)} 个文本文件")
            all_documents.extend(txt_documents)
            
            if txt_documents:
                print(f"   第一个文本文件内容长度: {len(txt_documents[0].page_content)} 字符")
                print(f"   第一个文本文件元数据: {txt_documents[0].metadata}")
        else:
            print("   未找到.txt文件")
    except Exception as e:
        print(f"   加载文本文件失败: {e}")
    
    # 2. 加载Markdown文件（如果存在）
    print("\n2. 加载Markdown文件:")
    try:
        md_files = [f for f in os.listdir("sample_documents") if f.endswith(".md")]
        if md_files:
            # 尝试下载必要的NLTK数据
            try:
                nltk.download('punkt', quiet=True)
                nltk.download('averaged_perceptron_tagger', quiet=True)
            except:
                pass  # 如果下载失败，继续尝试加载
            
            md_loader = DirectoryLoader(
                "sample_documents/",
                glob="*.md",
                loader_cls=UnstructuredMarkdownLoader,
                loader_kwargs={"mode": "elements"}  # 使用elements模式减少对NLTK的依赖
            )
            md_documents = md_loader.load()
            print(f"   成功加载 {len(md_documents)} 个Markdown文件")
            all_documents.extend(md_documents)
            
            if md_documents:
                print(f"   第一个Markdown文件内容长度: {len(md_documents[0].page_content)} 字符")
                print(f"   第一个Markdown文件元数据: {md_documents[0].metadata}")
        else:
            print("   未找到.md文件")
    except Exception as e:
        print(f"   加载Markdown文件失败: {e}")
        print("   提示: 可能需要安装NLTK数据，运行以下命令:")
        print("   python -c \"import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger')\"")
    
    # 3. 统计信息
    print(f"\n总共加载 {len(all_documents)} 个文档")
    return all_documents

def simple_split(text, chunk_size=1000, overlap=100):
    """
    简单的文本分割函数
    """
    if not text:
        return []
        
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
        if start >= len(text):
            break
    return chunks

def demonstrate_advanced_features(documents):
    """
    演示高级功能
    """
    print("\n=== 高级功能演示 ===")
    
    if not documents:
        print("   没有文档可处理")
        return
    
    # 1. 简单文本分割
    print("\n1. 简单文本分割:")
    try:
        doc = documents[0] if documents else None
        if doc and doc.page_content:
            chunks = simple_split(doc.page_content, chunk_size=500, overlap=50)
            print(f"   分割成 {len(chunks)} 个文本块")
            if chunks:
                print(f"   第一个文本块长度: {len(chunks[0])} 字符")
                print(f"   第一个文本块预览: {chunks[0][:100]}...")
        else:
            print("   没有可用的文档内容进行分割")
    except Exception as e:
        print(f"   文本分割失败: {e}")
    
    # 2. 显示文档统计信息
    print("\n2. 文档统计信息:")
    try:
        # 过滤掉空文档
        valid_documents = [doc for doc in documents if doc.page_content]
        if valid_documents:
            doc_lengths = [len(doc.page_content) for doc in valid_documents]
            print(f"   总文档数: {len(valid_documents)}")
            print(f"   平均文档长度: {sum(doc_lengths) / len(doc_lengths):.2f} 字符")
            print(f"   最大文档长度: {max(doc_lengths)} 字符")
            print(f"   最小文档长度: {min(doc_lengths)} 字符")
        else:
            print("   没有有效的文档内容")
    except Exception as e:
        print(f"   统计信息计算失败: {e}")

def main():
    """
    主函数
    """
    print("文档加载和处理演示")
    print("=" * 40)
    
    # 加载文档
    documents = load_documents()
    
    # 演示高级功能
    demonstrate_advanced_features(documents)
    
    print("\n" + "=" * 40)
    print("文档加载和处理演示完成")

if __name__ == "__main__":
    main()