import chromadb

# 1. 创建客户端，连接到本地持久化数据库
# 替换 `persist_directory` 为你的数据库实际路径[citation:2]
client = chromadb.PersistentClient(path="./data/vector_db")

# 2. 列出所有集合，确认你要查看的集合名称[citation:2]
print("所有集合列表：")
collections = client.list_collections()
for col in collections:
    print(f" - {col.name}")

# 3. 获取指定的集合（这里以名为‘my_documents’的集合为例）
collection_name = "kb_fdd49dfe-202a-455b-b0f4-6872a507c51f"  # 请替换为你的集合名
try:
    collection = client.get_collection(name=collection_name)
except Exception as e:
    print(f"获取集合 '{collection_name}' 失败: {e}")
    exit()

# 4. 查看集合中的内容
print(f"\n正在查看集合: {collection_name}")

# 方法二：使用 get() 获取全部数据（数据量大时需谨慎）[citation:2]
print("\n2. 获取全部数据 (get()):")
all_data = collection.get()
# 打印出所有ID和对应的文档文本
number =1 
for doc_id, document in zip(all_data['ids'], all_data['documents']):
    print(f"*************{number}*************")    
    print(f"ID: {doc_id} -> 内容: {document[:50]}...")  # 只打印前50个字符
    number += 1

# 方法三：使用 count() 查看数据总量[citation:2]
print(f"\n3. 集合中文档总数 (count()): {collection.count()}")