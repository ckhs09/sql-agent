import os
import mysql.connector
from dotenv import load_dotenv
import dashscope
from dashscope import Generation

# 加载环境变量
load_dotenv()

def create_connection():
    """
    创建数据库连接
    """
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'root'),
            database=os.getenv('DB_NAME', 'renren_fast')
        )
        print("成功连接到MySQL数据库")
        return connection
    except Exception as e:
        print(f"连接数据库失败: {e}")
        return None

def list_tables(connection):
    """
    列出数据库中的所有表
    """
    try:
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        cursor.close()
        return tables
    except Exception as e:
        print(f"查询表列表失败: {e}")
        return []

def get_table_schema(connection, table_name):
    """
    获取表的结构信息
    """
    try:
        cursor = connection.cursor()
        cursor.execute(f"DESCRIBE {table_name}")
        schema = cursor.fetchall()
        cursor.close()
        return schema
    except Exception as e:
        print(f"获取表结构失败: {e}")
        return []

def query_database(connection, sql_query):
    """
    执行SQL查询
    """
    try:
        cursor = connection.cursor()
        cursor.execute(sql_query)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        results = cursor.fetchall()
        cursor.close()
        return columns, results
    except Exception as e:
        print(f"执行查询失败: {e}")
        return None, None

def call_qwen(prompt):
    """
    调用通义千问模型
    """
    api_key = os.getenv('DASHSCOPE_API_KEY')
    if not api_key:
        raise ValueError("请在.env文件中设置DASHSCOPE_API_KEY")
    
    dashscope.api_key = api_key
    
    try:
        response = Generation.call(
            model='qwen-plus',
            prompt=prompt,
            max_tokens=500,
            temperature=0.7
        )
        
        if response.status_code == 200:
            return response.output.text
        else:
            raise Exception(f"API调用失败: {response.message}")
    except Exception as e:
        raise Exception(f"调用模型时发生错误: {str(e)}")

def main():
    """
    主函数
    """
    print("基于自然语言的数据库问答系统 (简化版)")
    print("=" * 50)
    
    # 创建数据库连接
    connection = create_connection()
    if not connection:
        return
    
    # 显示数据库中的表
    tables = list_tables(connection)
    print(f"\n数据库中的表: {', '.join(tables) if tables else '无'}")
    
    # 显示每个表的结构
    table_info = ""
    for table in tables:
        print(f"\n表名: {table}")
        schema = get_table_schema(connection, table)
        if schema:
            print("字段名 | 类型 | 是否为空 | 键 | 默认值 | 额外信息")
            print("-" * 60)
            table_info += f"表名: {table}\n"
            for column in schema:
                print(" | ".join(str(item) for item in column))
                table_info += f"  字段: {column[0]}, 类型: {column[1]}\n"
        else:
            print("无法获取表结构")
    
    # 交互式问答
    while True:
        print("\n" + "-" * 50)
        question = input("请输入您的问题 (输入 'quit' 退出, 'tables' 查看表数量): \n")
        
        if question.lower() == 'quit':
            print("谢谢使用，再见！")
            break
        
        if question.lower() == 'tables':
            print(f"数据库中共有 {len(tables)} 张表: {', '.join(tables)}")
            continue
        
        try:
            # 使用模型生成SQL查询
            print("\n正在生成SQL查询...")
            prompt = f"""
            你是一个MySQL数据库专家。请根据以下问题生成相应的SQL查询语句。

            数据库中的表信息如下：
            {table_info}

            请根据用户的问题生成正确的SQL查询语句。
            只需要输出SQL语句，不需要其他解释。

            用户问题: {question}
            SQL查询语句:
            """
            
            sql_query = call_qwen(prompt).strip()
            print(f"生成的SQL查询: {sql_query}")
            
            # 执行查询
            print("\n正在执行数据库查询...")
            columns, results = query_database(connection, sql_query)
            
            if columns is None or results is None:
                print("执行查询时发生错误")
                continue
            
            # 显示结果
            print("\n查询结果:")
            if not results:
                print("查询结果为空")
            else:
                header = " | ".join(columns)
                print(header)
                print("-" * len(header))
                for row in results:
                    print(" | ".join(str(item) for item in row))
            
            # 解释结果
            print("\nAI解释:")
            explain_prompt = f"""
            请用通俗易懂的语言解释以下数据库查询结果：
            
            问题: {question}
            查询结果:
            {results}
            """
            
            explanation = call_qwen(explain_prompt)
            print(explanation)
            
        except KeyboardInterrupt:
            print("\n用户中断操作")
            break
        except Exception as e:
            print(f"处理问题时发生错误: {e}")

if __name__ == "__main__":
    main()