import os
from dotenv import load_dotenv
from ali_llm import get_llm
from db_config import create_connection, create_sample_table, query_database, list_tables, get_table_schema

# 加载环境变量
load_dotenv()

def generate_sql_query(question, llm, table_info):
    """
    使用LLM将自然语言问题转换为SQL查询语句
    """
    # 构造提示词
    prompt = f"""
    你是一个MySQL数据库专家。请根据以下问题生成相应的SQL查询语句。

    数据库中的表信息如下：
    {table_info}

    请根据用户的问题生成正确的SQL查询语句。
    只需要输出SQL语句，不需要其他解释。
    如果问题不需要执行SQL查询（例如询问表的用途等），请回复"EXPLAIN_ONLY"。

    用户问题: {question}
    SQL查询语句:
    """
    
    # 调用LLM生成SQL查询
    sql_query = llm.invoke(prompt)
    return sql_query.strip()

def format_results(columns, results):
    """
    格式化查询结果
    """
    if not results:
        return "查询结果为空"
    
    # 创建表头
    header = " | ".join(columns)
    separator = "-" * len(header)
    
    # 格式化每一行数据
    rows = []
    for row in results:
        formatted_row = " | ".join(str(item) for item in row)
        rows.append(formatted_row)
    
    # 组合结果
    formatted_result = f"{header}\n{separator}\n" + "\n".join(rows)
    return formatted_result

def show_database_info(connection, llm):
    """
    显示数据库中的所有表及其结构
    """
    print("\n数据库信息:")
    print("=" * 50)
    
    # 列出所有表
    tables = list_tables(connection)
    if not tables:
        print("数据库中没有找到任何表")
        return "", []
    
    print(f"数据库中的表: {', '.join(tables)}")
    print("\n各表的结构信息:")
    
    # 显示每个表的结构
    table_info = ""
    table_list = []
    for table in tables:
        print(f"\n表名: {table}")
        columns_info = get_table_schema(connection, table)
        table_list.append((table, columns_info))
        if columns_info:
            headers = ["字段名", "类型", "是否为空", "键", "默认值", "额外信息"]
            header_line = " | ".join(headers)
            print(header_line)
            print("-" * len(header_line))
            
            table_info += f"表名: {table}\n"
            for column in columns_info:
                info_line = " | ".join(str(item) for item in column)
                print(info_line)
                # 添加到table_info中供LLM使用
                table_info += f"  字段: {column[0]}, 类型: {column[1]}, 是否为空: {column[2]}, 键: {column[3]}\n"
            print()
        else:
            print("无法获取表结构信息")
    
    return table_info, table_list

def explain_table_meaning(question, llm, table_list):
    """
    解释表的作用和意义
    """
    try:
        # 构造提示词
        table_descriptions = ""
        for table_name, columns_info in table_list:
            table_descriptions += f"表名: {table_name}\n"
            for column in columns_info:
                table_descriptions += f"  - {column[0]}: {column[1]}\n"
            table_descriptions += "\n"
        
        prompt = f"""
        你是一个数据库设计专家。请根据数据库表结构解释每张表的可能用途和意义。

        数据库表结构如下：
        {table_descriptions}

        用户问题: {question}
        
        请用通俗易懂的语言解释这些表可能代表的业务含义和用途。
        """
        
        explanation = llm.invoke(prompt)
        return explanation
    except Exception as e:
        return f"抱歉，解释表含义时出现错误: {str(e)}。根据数据库结构，共有 {len(table_list)} 张表。"

def main():
    """
    主函数：基于自然语言的数据库问答系统
    """
    print("基于自然语言的数据库问答系统")
    print("=" * 40)
    
    # 创建数据库连接
    connection = create_connection()
    if not connection:
        print("无法连接到数据库，程序退出")
        return
    
    # 创建示例表和数据
    create_sample_table(connection)
    
    # 获取LLM实例
    try:
        llm = get_llm()
    except Exception as e:
        print(f"无法初始化LLM: {e}")
        return
    
    # 显示数据库信息
    table_info, table_list = show_database_info(connection, llm)
    
    # 交互式问答循环
    while True:
        print("\n" + "-" * 40)
        question = input("请输入您的问题 (输入 'quit' 退出): \n")
        
        if question.lower() == 'quit':
            print("谢谢使用，再见！")
            break
        
        try:
            # 使用LLM生成SQL查询
            print("\n正在分析问题...")
            sql_query = generate_sql_query(question, llm, table_info)
            print(f"生成的SQL查询: {sql_query}")
            
            # 检查是否只需要解释，不需要执行SQL查询
            if sql_query == "EXPLAIN_ONLY":
                print("\nAI解释:")
                explanation = explain_table_meaning(question, llm, table_list)
                print(explanation)
                continue
            
            # 执行数据库查询
            print("\n正在执行数据库查询...")
            columns, results = query_database(connection, sql_query)
            
            if columns is None or results is None:
                print("执行查询时发生错误")
                continue
                
            # 格式化并显示结果
            print("\n查询结果:")
            formatted_result = format_results(columns, results)
            print(formatted_result)
            
            # 使用LLM解释结果
            print("\nAI解释:")
            explain_prompt = f"""
            请用通俗易懂的语言解释以下数据库查询结果：
            
            问题: {question}
            查询结果:
            {formatted_result}
            """
            
            explanation = llm.invoke(explain_prompt)
            print(explanation)
            
        except KeyboardInterrupt:
            print("\n用户中断操作")
            break
        except Exception as e:
            print(f"处理问题时发生错误: {e}")

if __name__ == "__main__":
    main()