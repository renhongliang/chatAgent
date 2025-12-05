# Quick Start Guide: Customer Support Agent

**Date**: 2025-01-27  
**Feature**: Customer Support Agent

## Overview

本指南提供快速启动和验证客服支持智能体系统的步骤。系统采用前后端分离架构，后端使用 Python + langchain + langgraph，前端通过 REST API 与后端通信。

## Prerequisites

### Backend Requirements
- Python 3.11+
- pip 或 poetry（包管理器）
- 至少 4GB RAM
- 2GB 可用磁盘空间（用于向量数据库和文件存储）

### Frontend Requirements
- Node.js 18+（如果前端需要构建）
- 现代浏览器（Chrome, Firefox, Edge, Safari）

### Optional: Local LLM
- Ollama 安装（如果使用本地模型）

## Backend Setup

### 1. 创建虚拟环境

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

主要依赖包括：
- `langchain>=0.1.0`
- `langgraph>=0.0.20`
- `fastapi>=0.104.0`
- `uvicorn[standard]>=0.24.0`
- `chromadb>=0.4.0`
- `pydantic>=2.0.0`

### 3. 配置环境变量

创建 `.env` 文件：

```env
# Model API Keys (根据需要配置)
DEEPSEEK_API_KEY=your_deepseek_api_key
QWEN_API_KEY=your_qwen_api_key

# Model Base URLs
DEEPSEEK_BASE_URL=https://api.deepseek.com
QWEN_BASE_URL=https://dashscope.aliyuncs.com

# Ollama (本地模型)
OLLAMA_BASE_URL=http://localhost:11434

# Vector Database
VECTOR_DB_PATH=./data/vector_db

# File Storage
FILE_STORAGE_PATH=./data/files

# Server
HOST=0.0.0.0
PORT=8000
```

### 4. 初始化默认知识库

系统启动时会自动创建默认的 base Q/A 对知识库：

```bash
python -m backend.src.services.knowledge_base_service init_default_kb
```

### 5. 启动后端服务

```bash
uvicorn backend.src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

服务将在 `http://localhost:8000` 启动。

### 6. 验证后端

访问健康检查端点：

```bash
curl http://localhost:8000/api/v1/health
```

应该返回：
```json
{"status": "healthy"}
```

## Frontend Setup

### 1. 安装依赖

```bash
cd frontend
npm install  # 或 yarn install
```

### 2. 配置 API 端点

在 `frontend/src/config/api.js` 中配置后端 API 地址：

```javascript
export const API_BASE_URL = 'http://localhost:8000/api/v1';
```

### 3. 启动前端开发服务器

```bash
npm run dev  # 或 yarn dev
```

前端将在 `http://localhost:3000` 启动（端口可能不同）。

## Basic Usage

### 1. 访问应用

打开浏览器访问前端地址（如 `http://localhost:3000`）。

### 2. 配置模型（可选）

- 进入设置页面
- 选择模型（DeepSeek、Qwen 或 Ollama）
- 配置 API 密钥（如果需要）
- 保存设置

### 3. 创建聊天会话

- 点击"新建会话"按钮
- 系统自动创建新会话并设为活动会话

### 4. 发送消息

- 在输入框中输入消息
- 选择流式或非流式模式
- 点击发送
- 等待智能体回复

### 5. 导入知识库（可选）

- 进入设置 → 知识库管理
- 点击"导入知识库"
- 选择文件（PDF、TXT 或 DOCX）
- 等待处理完成
- 知识库将自动激活

## Testing the System

### 1. 测试基础聊天

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "你好，请介绍一下你自己",
    "streaming": false
  }'
```

### 2. 测试流式响应

```bash
curl -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "message": "请详细说明你的功能",
    "streaming": true
  }'
```

### 3. 测试知识库查询

确保已导入知识库，然后发送相关查询：

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "根据知识库内容回答：什么是客服支持？",
    "streaming": false
  }'
```

### 4. 查看知识库列表

```bash
curl http://localhost:8000/api/v1/knowledge-bases
```

## Default Knowledge Base

系统默认包含一个 base Q/A 对形式的向量知识库，包含常见问题和答案。这个知识库在系统初始化时自动创建，包含：

- 系统功能介绍
- 常见使用问题
- 故障排除指南

## Troubleshooting

### 后端无法启动

1. 检查 Python 版本：`python --version`（需要 3.11+）
2. 检查依赖安装：`pip list | grep langchain`
3. 检查端口占用：`netstat -an | grep 8000`
4. 查看日志：检查控制台错误信息

### 模型调用失败

1. **DeepSeek/Qwen API 错误**：
   - 检查 API 密钥是否正确
   - 检查网络连接
   - 验证 API 端点 URL

2. **Ollama 连接失败**：
   - 确保 Ollama 服务正在运行：`ollama serve`
   - 检查 OLLAMA_BASE_URL 配置
   - 验证模型是否已下载：`ollama list`

### 知识库导入失败

1. 检查文件格式是否支持（PDF、TXT、DOCX）
2. 检查文件大小（建议 < 50MB）
3. 查看后端日志了解具体错误
4. 验证向量数据库路径可写

### 前端无法连接后端

1. 检查后端服务是否运行
2. 验证 API_BASE_URL 配置
3. 检查 CORS 设置（后端需要允许前端域名）
4. 查看浏览器控制台错误

## Next Steps

- 查看 [data-model.md](./data-model.md) 了解数据模型
- 查看 [contracts/openapi.yaml](./contracts/openapi.yaml) 了解 API 契约
- 查看 [research.md](./research.md) 了解技术决策
- 运行 `/speckit.tasks` 生成实施任务列表

## Validation Checklist

完成以下检查以确保系统正常工作：

- [ ] 后端服务成功启动
- [ ] 健康检查端点返回正常
- [ ] 前端可以访问并显示界面
- [ ] 可以创建新会话
- [ ] 可以发送消息并收到回复
- [ ] 流式响应正常工作
- [ ] 可以导入知识库
- [ ] 知识库查询返回相关结果
- [ ] 模型切换功能正常
- [ ] 错误处理显示友好消息

完成所有检查项后，系统即可投入使用。

