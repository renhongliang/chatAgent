# Data Model: Customer Support Agent

**Date**: 2025-01-27  
**Feature**: Customer Support Agent

## Overview

本文档定义了系统的核心数据模型，包括实体、属性、关系和验证规则。数据模型分为两部分：
1. **后端数据模型**：存储在服务器端（知识库、向量数据）
2. **前端数据模型**：存储在浏览器本地存储（会话、设置）

## Backend Data Models

### KnowledgeBase (知识库)

表示一个知识库实体，存储在服务器端。

**Fields**:
- `id` (str, UUID): 唯一标识符
- `name` (str): 知识库名称
- `description` (str, optional): 描述信息
- `status` (enum): 导入状态 - `pending`, `processing`, `ready`, `error`
- `file_path` (str, optional): 原始文件存储路径
- `file_type` (str): 文件类型 - `pdf`, `txt`, `docx`
- `vector_store_id` (str): 向量存储标识符（ChromaDB collection ID）
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 最后更新时间
- `metadata` (dict, optional): 额外元数据（文件大小、页数等）

**Validation Rules**:
- `name` 必须非空，最大长度 100 字符
- `file_type` 必须是支持的类型之一
- `status` 必须是有效状态值

**Relationships**:
- 一个知识库对应一个向量存储集合
- 一个知识库可以包含多个文档块（chunks）

### DocumentChunk (文档块)

表示从文档中提取的文本块，用于向量化存储。

**Fields**:
- `id` (str, UUID): 唯一标识符
- `knowledge_base_id` (str): 所属知识库 ID
- `content` (str): 文本内容
- `metadata` (dict): 元数据（页码、位置、来源等）
- `embedding` (list[float]): 向量嵌入（存储时）
- `created_at` (datetime): 创建时间

**Validation Rules**:
- `content` 必须非空
- `knowledge_base_id` 必须引用存在的知识库

### VectorSearchResult (向量搜索结果)

表示向量搜索的结果项。

**Fields**:
- `content` (str): 匹配的文本内容
- `score` (float): 相似度分数
- `metadata` (dict): 元数据（来源知识库、位置等）
- `knowledge_base_id` (str): 来源知识库 ID

## Frontend Data Models

### ChatSession (聊天会话)

表示一个聊天会话，存储在浏览器本地存储。

**Fields**:
- `id` (str, UUID): 唯一标识符
- `title` (str, optional): 会话标题（自动生成或用户设置）
- `created_at` (datetime): 创建时间
- `updated_at` (datetime): 最后更新时间
- `messages` (list[Message]): 消息列表
- `is_active` (bool): 是否为活动会话

**Validation Rules**:
- `id` 必须唯一
- `messages` 必须是有序列表

**Storage**: localStorage key: `chat_sessions`

### Message (消息)

表示会话中的一条消息。

**Fields**:
- `id` (str, UUID): 唯一标识符
- `session_id` (str): 所属会话 ID
- `role` (enum): 角色 - `user`, `assistant`
- `content` (str): 消息内容
- `timestamp` (datetime): 时间戳
- `metadata` (dict, optional): 元数据（流式标记、错误信息等）

**Validation Rules**:
- `content` 必须非空
- `role` 必须是有效角色
- `timestamp` 必须有效

### UserSettings (用户设置)

表示用户配置，存储在浏览器本地存储。

**Fields**:
- `selected_model` (str): 选中的模型标识符 - `deepseek`, `qwen`, `ollama`
- `model_config` (dict): 模型配置
  - `deepseek`: `{ "api_key": str, "base_url": str, "model": str }`
  - `qwen`: `{ "api_key": str, "base_url": str, "model": str }`
  - `ollama`: `{ "base_url": str, "model": str }`
- `active_knowledge_bases` (list[str]): 活动知识库 ID 列表
- `streaming_enabled` (bool): 是否启用流式响应（默认 true）
- `updated_at` (datetime): 最后更新时间

**Validation Rules**:
- `selected_model` 必须是支持的模型之一
- `active_knowledge_bases` 中的 ID 必须引用存在的知识库

**Storage**: localStorage key: `user_settings`

## API Request/Response Models

### ChatRequest (聊天请求)

**Fields**:
- `message` (str): 用户消息内容
- `session_id` (str, optional): 会话 ID（新建会话时可选）
- `streaming` (bool): 是否使用流式响应
- `model` (str, optional): 指定使用的模型（覆盖用户设置）

**Validation Rules**:
- `message` 必须非空，最大长度 10000 字符
- `streaming` 必须是布尔值

### ChatResponse (聊天响应 - 非流式)

**Fields**:
- `session_id` (str): 会话 ID
- `message_id` (str): 消息 ID
- `content` (str): 智能体回复内容
- `sources` (list[VectorSearchResult], optional): 引用的知识库来源
- `timestamp` (datetime): 响应时间戳

### ChatStreamChunk (聊天流式响应块)

**Fields**:
- `chunk` (str): 文本块内容
- `done` (bool): 是否完成
- `message_id` (str): 消息 ID
- `session_id` (str): 会话 ID

### KnowledgeBaseListResponse (知识库列表响应)

**Fields**:
- `knowledge_bases` (list[KnowledgeBaseInfo]): 知识库列表
- `total` (int): 总数

### KnowledgeBaseInfo (知识库信息)

**Fields**:
- `id` (str): 知识库 ID
- `name` (str): 名称
- `status` (str): 状态
- `created_at` (datetime): 创建时间
- `file_type` (str): 文件类型

### ErrorResponse (错误响应)

**Fields**:
- `error` (str): 错误类型
- `message` (str): 用户友好的错误消息
- `details` (dict, optional): 错误详情（开发模式）
- `retryable` (bool): 是否可重试

## State Transitions

### KnowledgeBase Status Flow

```
pending → processing → ready
                ↓
              error
```

- `pending`: 文件已上传，等待处理
- `processing`: 正在处理文件（解析、分块、向量化）
- `ready`: 处理完成，可用于查询
- `error`: 处理失败

### Chat Session Lifecycle

```
created → active → archived (optional)
```

- `created`: 会话已创建
- `active`: 会话正在使用
- `archived`: 会话已归档（未来功能）

## Data Relationships

```
UserSettings
  ├── selected_model → ModelConfig
  └── active_knowledge_bases → [KnowledgeBase]

KnowledgeBase
  ├── vector_store_id → ChromaDB Collection
  └── document_chunks → [DocumentChunk]

ChatSession
  └── messages → [Message]

Message
  └── session_id → ChatSession
```

## Validation and Constraints

### General Rules
- 所有 UUID 必须符合 UUID v4 格式
- 所有时间戳使用 ISO 8601 格式
- 字符串字段有最大长度限制
- 枚举字段必须使用预定义值

### Business Rules
- 一个会话至少包含一条消息
- 知识库必须处于 `ready` 状态才能被查询
- 用户设置中的 `active_knowledge_bases` 必须引用存在的知识库
- 消息必须按时间顺序排列

## Data Persistence

### Backend Storage
- **知识库元数据**: 文件系统或数据库（SQLite/PostgreSQL）
- **向量数据**: ChromaDB 持久化存储
- **原始文件**: 文件系统存储

### Frontend Storage
- **会话数据**: localStorage (key: `chat_sessions`)
- **用户设置**: localStorage (key: `user_settings`)
- **存储格式**: JSON 序列化

## Migration and Versioning

- 数据模型版本通过 schema version 字段管理
- 前端存储包含版本号，支持迁移
- 后端 API 版本通过 URL 路径管理（v1, v2, ...）

