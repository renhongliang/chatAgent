# Tasks: Customer Support Agent

**Input**: Design documents from `/specs/001-customer-support-agent/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL - not explicitly requested in specification, so test tasks are not included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths follow plan.md structure (前后端分离)

**Constitution Compliance**: All file paths and module organization follow Principle II (Consistent Project Structure) and Principle III (Modular Organization). Modules have single responsibilities and dependencies are explicit.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per implementation plan (backend/src/, frontend/src/, tests/)
- [x] T002 Initialize Python 3.11+ project with langchain and langgraph dependencies in backend/requirements.txt (MANDATORY per Constitution Principle VI)
- [x] T003 [P] Create backend/src/ directory structure (agent/, tools/, prompt/, api/, models/, services/, lib/)
- [x] T004 [P] Create frontend/src/ directory structure (components/, pages/, services/, utils/)
- [x] T005 [P] Configure linting and formatting tools (black, ruff, mypy) in backend/
- [x] T006 [P] Create backend/.env.example with environment variable templates
- [x] T007 [P] Create backend/src/__init__.py and module __init__.py files

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T008 Create base Pydantic models in backend/src/models/base.py (BaseModel with common fields)
- [x] T009 [P] Implement environment configuration management in backend/src/lib/config.py
- [x] T010 [P] Setup FastAPI application structure in backend/src/api/main.py
- [x] T011 [P] Configure CORS middleware in backend/src/api/main.py
- [x] T012 [P] Implement error handling infrastructure in backend/src/lib/errors.py
- [x] T013 [P] Setup logging configuration in backend/src/lib/logging_config.py
- [x] T014 [P] Create ChromaDB client wrapper in backend/src/lib/vector_db.py
- [x] T015 [P] Create file storage utility in backend/src/lib/file_storage.py
- [x] T016 Implement default knowledge base initialization service in backend/src/services/knowledge_base_service.py (base Q/A pairs)
- [x] T017 Create model factory/registry in backend/src/lib/model_factory.py (DeepSeek, Qwen, Ollama support)
- [x] T018 [P] Create embedding model configuration in backend/src/lib/embeddings.py
- [x] T019 Setup uvicorn server configuration and startup script in backend/

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - 基础聊天通信 (Priority: P1) 🎯 MVP

**Goal**: 用户可以通过聊天界面与支持智能体进行沟通。智能体查询知识库以提供相关回复。用户可以选择流式和非流式响应模式。

**Independent Test**: 可以通过打开聊天界面、发送消息并验证智能体使用知识库中的相关信息进行回复来完全测试。当用户能够成功通信并在流式和非流式模式下接收回复时，测试完成。

### Implementation for User Story 1

- [x] T020 [P] [US1] Create ChatRequest model in backend/src/models/chat_models.py
- [x] T021 [P] [US1] Create ChatResponse model in backend/src/models/chat_models.py
- [x] T022 [P] [US1] Create ChatStreamChunk model in backend/src/models/chat_models.py
- [x] T023 [P] [US1] Create VectorSearchResult model in backend/src/models/chat_models.py
- [x] T024 [US1] Implement vector search tool in backend/src/tools/vector_search_tool.py (RAG retrieval from ChromaDB)
- [x] T025 [US1] Create prompt template for RAG in backend/src/prompt/rag_prompt.py
- [x] T026 [US1] Implement LangGraph agent state schema in backend/src/agent/state.py
- [x] T027 [US1] Implement knowledge base retrieval node in backend/src/agent/nodes/retrieve_node.py
- [x] T028 [US1] Implement response generation node in backend/src/agent/nodes/generate_node.py
- [x] T029 [US1] Implement error handling node in backend/src/agent/nodes/error_node.py
- [x] T030 [US1] Create LangGraph workflow in backend/src/agent/workflow.py (StateGraph with retrieve → generate flow)
- [x] T031 [US1] Implement chat service in backend/src/services/chat_service.py (orchestrates agent workflow)
- [x] T032 [US1] Implement non-streaming chat endpoint in backend/src/api/routes/chat.py (POST /api/v1/chat)
- [x] T033 [US1] Implement streaming chat endpoint in backend/src/api/routes/chat.py (POST /api/v1/chat/stream with SSE)
- [x] T034 [US1] Create frontend chat interface component in frontend/src/components/ChatInterface.tsx (or .jsx)
- [x] T035 [US1] Create frontend message display component in frontend/src/components/MessageList.tsx
- [x] T036 [US1] Create frontend message input component in frontend/src/components/MessageInput.tsx
- [x] T037 [US1] Implement API client service for chat in frontend/src/services/chatApi.ts
- [x] T038 [US1] Implement streaming response handler in frontend/src/services/chatApi.ts (EventSource for SSE)
- [x] T039 [US1] Create chat page in frontend/src/pages/ChatPage.tsx (or .jsx)
- [x] T040 [US1] Add streaming/non-streaming mode toggle in frontend/src/components/ChatInterface.tsx
- [x] T041 [US1] Implement error display and retry functionality in frontend/src/components/ErrorDisplay.tsx

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - 聊天会话管理 (Priority: P2)

**Goal**: 用户可以创建新的聊天会话、查看现有会话和删除会话。每个会话独立维护其对话历史。

**Independent Test**: 可以通过创建新会话、在该会话中发送消息、创建其他会话、查看会话列表和删除会话来完全测试。当用户能够成功管理多个独立的聊天会话时，测试完成。

### Implementation for User Story 2

- [x] T042 [P] [US2] Create ChatSession model in frontend/src/models/ChatSession.ts (TypeScript interface)
- [x] T043 [P] [US2] Create Message model in frontend/src/models/Message.ts (TypeScript interface)
- [x] T044 [US2] Implement localStorage session storage service in frontend/src/services/sessionStorage.ts
- [x] T045 [US2] Create session management service in frontend/src/services/sessionService.ts (create, list, delete, switch)
- [x] T046 [US2] Create session list component in frontend/src/components/SessionList.tsx
- [x] T047 [US2] Create session item component in frontend/src/components/SessionItem.tsx
- [x] T048 [US2] Implement create new session functionality in frontend/src/components/SessionList.tsx
- [x] T049 [US2] Implement delete session functionality in frontend/src/components/SessionItem.tsx
- [x] T050 [US2] Implement session switching functionality in frontend/src/components/SessionList.tsx
- [x] T051 [US2] Integrate session management with chat interface in frontend/src/pages/ChatPage.tsx
- [x] T052 [US2] Implement session title generation/editing in frontend/src/components/SessionItem.tsx
- [x] T053 [US2] Add session persistence on message send/receive in frontend/src/services/chatApi.ts
- [x] T054 [US2] Implement session preview (last message preview) in frontend/src/components/SessionItem.tsx

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - 设置配置 (Priority: P3)

**Goal**: 用户可以配置模型设置（选择要使用的 AI 模型）和知识库设置（导入、查看和管理多个知识库）。这些设置影响智能体处理查询和检索信息的方式。

**Independent Test**: 可以通过访问设置、选择不同模型、导入知识库、查看知识库内容并验证聊天回复反映所选模型和知识库配置来完全测试。当用户能够成功配置并应用影响智能体行为的设置时，测试完成。

### Implementation for User Story 3

- [x] T055 [P] [US3] Create UserSettings model in frontend/src/models/UserSettings.ts
- [x] T056 [P] [US3] Create KnowledgeBase model in backend/src/models/knowledge_base_models.py
- [x] T057 [P] [US3] Create KnowledgeBaseInfo model in backend/src/models/knowledge_base_models.py
- [x] T058 [P] [US3] Create ModelInfo model in backend/src/models/model_models.py
- [x] T059 [US3] Implement localStorage settings storage service in frontend/src/services/settingsStorage.ts
- [x] T060 [US3] Create settings management service in frontend/src/services/settingsService.ts
- [x] T061 [US3] Implement knowledge base service in backend/src/services/knowledge_base_service.py (list, create, get, delete)
- [x] T062 [US3] Implement document processing pipeline in backend/src/services/document_processor.py (load, chunk, embed, store)
- [x] T063 [US3] Implement file upload handler in backend/src/api/routes/knowledge_bases.py (POST /api/v1/knowledge-bases)
- [x] T064 [US3] Implement knowledge base list endpoint in backend/src/api/routes/knowledge_bases.py (GET /api/v1/knowledge-bases)
- [x] T065 [US3] Implement knowledge base detail endpoint in backend/src/api/routes/knowledge_bases.py (GET /api/v1/knowledge-bases/{kb_id})
- [x] T066 [US3] Implement knowledge base delete endpoint in backend/src/api/routes/knowledge_bases.py (DELETE /api/v1/knowledge-bases/{kb_id})
- [x] T067 [US3] Implement models list endpoint in backend/src/api/routes/models.py (GET /api/v1/models)
- [x] T068 [US3] Create settings page component in frontend/src/pages/SettingsPage.tsx
- [x] T069 [US3] Create model selection component in frontend/src/components/ModelSelector.tsx
- [ ] T070 [US3] Create model configuration form in frontend/src/components/ModelConfigForm.tsx (Optional - model config handled by backend)
- [x] T071 [US3] Create knowledge base list component in frontend/src/components/KnowledgeBaseList.tsx
- [x] T072 [US3] Create knowledge base upload component in frontend/src/components/KnowledgeBaseUpload.tsx
- [ ] T073 [US3] Create knowledge base detail view component in frontend/src/components/KnowledgeBaseDetail.tsx (Optional - can view via list)
- [x] T074 [US3] Implement API client for knowledge bases in frontend/src/services/knowledgeBaseApi.ts
- [x] T075 [US3] Implement API client for models in frontend/src/services/modelApi.ts
- [x] T076 [US3] Integrate model selection with chat service (apply selected model to chat requests)
- [x] T077 [US3] Integrate active knowledge bases with vector search (query only active knowledge bases)
- [x] T078 [US3] Implement knowledge base status display (pending, processing, ready, error) in frontend/src/components/KnowledgeBaseList.tsx
- [x] T079 [US3] Add file format validation in backend/src/api/routes/knowledge_bases.py (PDF, TXT, DOCX only)
- [ ] T080 [US3] Implement background task processing for knowledge base import in backend/src/services/knowledge_base_service.py (Simplified - synchronous processing for now)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T081 [P] Add health check endpoint in backend/src/api/routes/health.py (GET /api/v1/health)
- [ ] T082 [P] Implement request validation middleware in backend/src/api/middleware/validation.py
- [ ] T083 [P] Add request/response logging middleware in backend/src/api/middleware/logging.py
- [ ] T084 [P] Implement rate limiting (if needed) in backend/src/api/middleware/rate_limit.py
- [ ] T085 [P] Add comprehensive error messages for all error scenarios (FR-023, FR-024)
- [ ] T086 [P] Implement retry logic for recoverable errors in frontend/src/services/chatApi.ts
- [ ] T087 [P] Add loading states and indicators in frontend components
- [ ] T088 [P] Implement message length validation and truncation in frontend/src/components/MessageInput.tsx
- [ ] T089 [P] Add keyboard shortcuts for common actions (new session, send message)
- [ ] T090 [P] Implement session auto-save functionality
- [ ] T091 [P] Add export/import session functionality (optional enhancement)
- [ ] T092 [P] Optimize vector search performance (batch queries, caching)
- [ ] T093 [P] Add monitoring and observability (logging, metrics)
- [ ] T094 [P] Create comprehensive README.md with setup instructions
- [ ] T095 [P] Update quickstart.md validation checklist
- [ ] T096 [P] Code cleanup and refactoring
- [ ] T097 [P] Performance optimization across all stories

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Depends on US1 for chat interface integration
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on US1 for model/knowledge base integration with chat

### Within Each User Story

- Models before services
- Services before endpoints/UI
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, user stories can start in parallel (if team capacity allows)
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all models for User Story 1 together:
Task: "Create ChatRequest model in backend/src/models/chat_models.py"
Task: "Create ChatResponse model in backend/src/models/chat_models.py"
Task: "Create ChatStreamChunk model in backend/src/models/chat_models.py"
Task: "Create VectorSearchResult model in backend/src/models/chat_models.py"

# Launch frontend components in parallel:
Task: "Create frontend chat interface component in frontend/src/components/ChatInterface.tsx"
Task: "Create frontend message display component in frontend/src/components/MessageList.tsx"
Task: "Create frontend message input component in frontend/src/components/MessageInput.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (backend agent + API)
   - Developer B: User Story 1 (frontend UI)
   - Developer C: User Story 2 (frontend session management)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Frontend uses TypeScript/JavaScript (adjust file extensions based on chosen framework)
- Backend follows Python module structure with clear separation (tools/, prompt/, agent/)

