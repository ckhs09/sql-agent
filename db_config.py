import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def create_connection():
    """
    创建数据库连接
    """
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            database=os.getenv('DB_NAME', 'test_db'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', '')
        )
        
        if connection.is_connected():
            print("成功连接到MySQL数据库")
            return connection
            
    except Error as e:
        print(f"连接MySQL时出错: {e}")
        return None

def create_sample_table(connection):
    """
    创建示例表并插入一些数据
    """
    cursor = connection.cursor()
    
    # 创建表
    create_table_query = """
    CREATE TABLE IF NOT EXISTS employees (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        department VARCHAR(100),
        salary DECIMAL(10, 2),
        hire_date DATE
    )
    """
    
    try:
        cursor.execute(create_table_query)
        
        # 检查是否已存在数据
        cursor.execute("SELECT COUNT(*) FROM employees")
        count = cursor.fetchone()[0]
        
        if count == 0:
            # 插入示例数据
            insert_query = """
            INSERT INTO employees (name, department, salary, hire_date) 
            VALUES (%s, %s, %s, %s)
            """
            sample_data = [
                ("张三", "工程部", 8000.00, "2022-03-15"),
                ("李四", "市场部", 7500.00, "2021-11-20"),
                ("王五", "人事部", 6500.00, "2020-07-01"),
                ("赵六", "工程部", 9500.00, "2019-05-12"),
                ("钱七", "财务部", 7000.00, "2023-01-30")
            ]
            
            cursor.executemany(insert_query, sample_data)
            connection.commit()
            print("示例数据已插入")
        
        print("employees表已创建并准备就绪")
        
    except Error as e:
        print(f"创建表或插入数据时出错: {e}")
        
    finally:
        cursor.close()

def query_database(connection, query):
    """
    执行数据库查询并返回结果
    """
    cursor = connection.cursor()
    
    try:
        cursor.execute(query)
        result = cursor.fetchall()
        columns = [i[0] for i in cursor.description]
        return columns, result
    except Error as e:
        print(f"执行查询时出错: {e}")
        return None, None
    finally:
        cursor.close()

def list_tables(connection):
    """
    列出数据库中的所有表
    """
    try:
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        cursor.close()
        return [table[0] for table in tables]
    except Error as e:
        print(f"查询表列表时出错: {e}")
        return []

def get_table_schema(connection, table_name):
    """
    获取指定表的结构信息
    """
    try:
        cursor = connection.cursor()
        cursor.execute(f"DESCRIBE {table_name}")
        columns_info = cursor.fetchall()
        cursor.close()
        return columns_info
    except Error as e:
        print(f"获取表结构时出错: {e}")
        return []