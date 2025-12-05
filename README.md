# 🤖 客服支持智能体 (Customer Support Agent)

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![React](https://img.shields.io/badge/React-18-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.1+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**基于 LangChain 和 LangGraph 的智能客服系统，支持 RAG（检索增强生成）和多模型切换**

[功能特性](#-核心功能) • [快速开始](#-快速开始) • [部署指南](#-部署指南) • [API 文档](#-api-文档)

</div>

---

## ✨ 项目简介

客服支持智能体是一个现代化的 AI 客服系统，采用前后端分离架构，集成了最新的 RAG（检索增强生成）技术。系统支持多种大语言模型（DeepSeek、Qwen、Ollama），可以基于知识库提供精准的客服支持。

### 🎯 为什么选择这个项目？

- 🚀 **开箱即用**：内置默认知识库，无需复杂配置即可开始使用
- 🔧 **易于扩展**：模块化设计，`tools`、`prompt`、`agent` 文件夹分离，方便添加新功能
- 💡 **多模型支持**：支持 DeepSeek、Qwen API 和本地 Ollama 模型
- 📚 **知识库管理**：支持多个知识库，支持 PDF、TXT、DOCX 文件导入
- 💬 **多轮对话**：支持上下文记忆，提供连贯的对话体验
- 🎨 **现代化 UI**：React + TypeScript，界面美观，交互流畅

---

## 🌟 核心功能

### 1. 💬 智能对话
- **流式/非流式响应**：支持实时流式输出和完整响应两种模式
- **多轮对话**：自动维护对话上下文，支持连续对话
- **Markdown 渲染**：支持表格、代码块等 Markdown 格式显示

### 2. 📚 知识库管理
- **多知识库支持**：可同时管理多个知识库
- **文件导入**：支持 PDF、TXT、DOCX 格式文件上传
- **向量检索**：基于 ChromaDB 的向量相似度搜索（RAG）
- **智能检索**：自动从知识库中检索相关信息并生成回答

### 3. 🤖 多模型支持
- **DeepSeek**：支持 DeepSeek API
- **Qwen**：支持通义千问 API
- **Ollama**：支持本地 Ollama 模型（无需 API Key）

### 4. 💾 会话管理
- **会话列表**：创建、删除、重命名会话
- **会话导出**：将会话导出为 Markdown 文件
- **会话折叠**：支持会话列表的折叠/展开
- **消息预览**：显示会话的最后一条消息预览

### 5. ⚙️ 个性化设置
- **基本信息配置**：自定义产品名称、用户名称、智能体名称
- **模型选择**：在设置中选择使用的 AI 模型
- **知识库激活**：选择哪些知识库参与检索

---

## 🛠️ 技术栈

### 后端
- **Python 3.11+** - 编程语言
- **FastAPI** - 现代、快速的 Web 框架
- **LangChain & LangGraph** - AI 应用开发框架（核心）
- **ChromaDB** - 向量数据库，用于 RAG
- **Pydantic** - 数据验证和设置管理
- **Uvicorn** - ASGI 服务器

### 前端
- **React 18** - UI 框架
- **TypeScript** - 类型安全
- **Vite** - 快速构建工具
- **React Markdown** - Markdown 渲染

---

## 🚀 快速开始

### 前置要求

- **Python 3.11+**
- **Node.js 18+** 和 npm/yarn/pnpm
- （可选）**Ollama**：用于本地模型（[下载地址](https://ollama.ai/)）

### 安装步骤

#### 1️⃣ 克隆项目

```bash
git clone <repository-url>
cd chatAgent
```

#### 2️⃣ 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows PowerShell
venv\Scripts\Activate.ps1
# Windows CMD
venv\Scripts\activate.bat
# Linux/macOS
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
# Windows
copy .env.example .env
# Linux/macOS
cp .env.example .env
```

#### 3️⃣ 配置环境变量

编辑 `backend/.env` 文件，至少配置以下内容：

**最小配置（仅使用 Ollama）**：
```env
OLLAMA_BASE_URL=http://localhost:11434
```

**完整配置（使用 DeepSeek/Qwen）**：
```env
# DeepSeek API
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com

# Qwen API（可选）
QWEN_API_KEY=your_qwen_api_key_here
QWEN_BASE_URL=https://dashscope.aliyuncs.com

# Ollama（可选）
OLLAMA_BASE_URL=http://localhost:11434
```

#### 4️⃣ 前端设置

```bash
cd ../frontend

# 安装依赖
npm install
# 或
yarn install
# 或
pnpm install
```

#### 5️⃣ 启动服务

**启动后端**（在 `backend/` 目录）：
```bash
python run.py
```

后端将在 http://localhost:8000 启动

**启动前端**（在新终端，`frontend/` 目录）：
```bash
npm run dev
```

前端将在 http://localhost:3000 启动

#### 6️⃣ 验证安装

1. 访问 http://localhost:8000/docs 查看 API 文档
2. 访问 http://localhost:3000 打开前端界面
3. 发送一条测试消息："什么是客服支持智能体？"

---

## 📦 部署指南

### 开发环境部署

开发环境使用上述"快速开始"步骤即可。

### 生产环境部署

#### 后端部署

**使用 Gunicorn + Uvicorn Workers**：

```bash
cd backend
pip install gunicorn

# 启动服务
gunicorn src.api.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

**使用 Docker**（推荐）：

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "run.py"]
```

```bash
docker build -t chatagent-backend ./backend
docker run -p 8000:8000 --env-file ./backend/.env chatagent-backend
```

#### 前端部署

**构建生产版本**：

```bash
cd frontend
npm run build
```

构建产物在 `frontend/dist/` 目录。

**使用 Nginx**：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    root /path/to/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**使用 Docker**：

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine as builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### 环境变量配置

生产环境需要配置以下环境变量：

```env
# 模型 API Keys
DEEPSEEK_API_KEY=your_production_key
QWEN_API_KEY=your_production_key

# 数据库路径（使用绝对路径）
VECTOR_DB_PATH=/app/data/vector_db
FILE_STORAGE_PATH=/app/data/files

# 服务器配置
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
```

---

## 📖 使用指南

### 基本使用流程

1. **启动服务**：按照"快速开始"步骤启动前后端
2. **打开界面**：访问 http://localhost:3000
3. **开始对话**：在输入框中输入问题，点击发送
4. **查看回复**：智能体会基于知识库返回答案

### 知识库管理

1. **打开设置**：点击会话列表底部的"设置"按钮
2. **上传文件**：在"知识库管理"部分上传 PDF/TXT/DOCX 文件
3. **等待处理**：文件会自动处理并建立向量索引
4. **激活知识库**：勾选要使用的知识库

### 会话管理

- **创建会话**：点击"新建会话"按钮
- **重命名会话**：双击会话标题或点击编辑按钮
- **删除会话**：点击会话右侧的删除按钮
- **导出会话**：点击聊天界面右上角的"导出"按钮

### 模型切换

1. 打开设置页面
2. 在"模型设置"中选择要使用的模型
3. 设置会立即生效

---

## 📚 API 文档

### 主要端点

#### 聊天接口

**POST** `/api/v1/chat` - 非流式聊天
```json
{
  "message": "用户消息",
  "session_id": "可选会话ID",
  "streaming": false,
  "model": "可选模型类型",
  "knowledge_base_ids": ["知识库ID列表"],
  "chat_history": [{"role": "user", "content": "..."}]
}
```

**POST** `/api/v1/chat/stream` - 流式聊天（SSE）

#### 知识库接口

- **GET** `/api/v1/knowledge-bases` - 获取知识库列表
- **POST** `/api/v1/knowledge-bases` - 上传知识库文件
- **GET** `/api/v1/knowledge-bases/{kb_id}` - 获取知识库详情
- **DELETE** `/api/v1/knowledge-bases/{kb_id}` - 删除知识库

#### 模型接口

- **GET** `/api/v1/models` - 获取可用模型列表

完整 API 文档：访问 http://localhost:8000/docs（Swagger UI）

---

## 🏗️ 项目结构

```
chatAgent/
├── backend/                 # 后端代码
│   ├── src/
│   │   ├── agent/          # LangGraph agent 工作流
│   │   │   ├── nodes/      # 工作流节点（检索、生成、错误处理）
│   │   │   ├── state.py    # Agent 状态定义
│   │   │   └── workflow.py # 工作流定义
│   │   ├── api/            # FastAPI 路由
│   │   │   └── routes/     # API 端点
│   │   ├── lib/            # 共享工具库
│   │   │   ├── config.py   # 配置管理
│   │   │   ├── vector_db.py # 向量数据库
│   │   │   └── model_factory.py # 模型工厂
│   │   ├── models/         # Pydantic 数据模型
│   │   ├── prompt/         # 提示词模板
│   │   ├── services/       # 业务逻辑服务
│   │   └── tools/          # Agent 工具（可扩展）
│   ├── requirements.txt    # Python 依赖
│   └── run.py              # 启动脚本
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── components/     # React 组件
│   │   ├── pages/          # 页面组件
│   │   ├── services/       # API 客户端
│   │   └── models/         # TypeScript 类型定义
│   └── package.json        # Node.js 依赖
└── specs/                  # 设计文档
```

---

## 🔧 开发指南

### 添加新功能

#### 添加新的 Agent 工具

1. 在 `backend/src/tools/` 创建新工具文件
2. 继承 `BaseTool` 类
3. 在 `agent/workflow.py` 中集成工具

#### 添加新的 API 端点

1. 在 `backend/src/api/routes/` 创建新路由文件
2. 在 `backend/src/api/main.py` 中注册路由

#### 添加前端组件

1. 在 `frontend/src/components/` 创建新组件
2. 在相应页面中引入使用

### 代码规范

```bash
# 后端代码格式化
cd backend
black src/
ruff check src/

# 前端代码检查
cd frontend
npm run lint
```

---

## 🐛 常见问题

### Q: 后端启动失败，提示模块未找到？

**A**: 确保已激活虚拟环境并安装所有依赖：
```bash
source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

### Q: 模型调用失败，提示 API Key 未配置？

**A**: 检查 `backend/.env` 文件中的 API Key 配置，确保没有多余空格。

### Q: 前端无法连接后端？

**A**: 
1. 确认后端正在运行（http://localhost:8000）
2. 检查浏览器控制台的 CORS 错误
3. 确认 `VITE_API_BASE_URL` 配置正确

### Q: 知识库上传后无法检索？

**A**: 
1. 检查知识库状态是否为 "ready"
2. 查看后端日志确认文件处理是否成功
3. 确认向量数据库目录权限

### Q: 流式响应不工作？

**A**: 
1. 检查浏览器是否支持 SSE
2. 查看网络面板确认 SSE 连接是否建立
3. 检查后端日志是否有错误

---

## 🤝 贡献

欢迎贡献代码！请遵循以下步骤：

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 贡献指南

- 代码风格：后端使用 Black 和 Ruff，前端使用 ESLint
- 提交信息：使用清晰的提交信息
- 测试：添加新功能时请添加相应测试

---

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - AI 应用开发框架
- [LangGraph](https://github.com/langchain-ai/langgraph) - 状态机工作流框架
- [FastAPI](https://github.com/tiangolo/fastapi) - 现代 Web 框架
- [ChromaDB](https://github.com/chroma-core/chroma) - 向量数据库

---

## 📞 支持

- 📖 **文档**：查看 `specs/` 目录下的设计文档
- 🐛 **问题反馈**：在 GitHub Issues 中提交
- 💬 **讨论**：在 GitHub Discussions 中参与讨论

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给个 Star！**

Made with ❤️ by the community

</div>
