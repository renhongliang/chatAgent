# Research: Customer Support Agent

**Date**: 2025-01-27  
**Feature**: Customer Support Agent  
**Purpose**: Resolve technical decisions and clarify implementation approaches

## Technology Decisions

### 1. Vector Database Selection

**Decision**: Use ChromaDB as primary vector database with FAISS as alternative option

**Rationale**:
- ChromaDB: Easy to use, persistent storage, good langchain integration, supports metadata filtering
- FAISS: High performance, in-memory option, good for development/testing
- Both are well-supported in langchain ecosystem
- ChromaDB better for production (persistence), FAISS for development (simplicity)

**Alternatives considered**:
- Pinecone: Cloud service, requires API key, adds external dependency
- Weaviate: More complex setup, overkill for single-user system
- Qdrant: Good option but ChromaDB has better langchain integration

**Implementation notes**:
- Use ChromaDB for production vector storage
- Support FAISS as fallback for lightweight deployments
- Default base knowledge library uses ChromaDB with Q/A pairs

### 2. RAG Implementation Pattern

**Decision**: Use langchain's RAG chain pattern with custom retrieval and generation steps

**Rationale**:
- langchain provides standard RAG abstractions (RetrievalQA, ConversationalRetrievalChain)
- Supports multiple knowledge bases through vector store merging
- Easy to customize retrieval (top-k, similarity threshold)
- Compatible with langgraph for workflow orchestration

**Implementation approach**:
1. Document loading and chunking (langchain document loaders)
2. Embedding generation (using langchain embeddings)
3. Vector store creation and querying
4. Context injection into LLM prompts
5. Response generation with streaming support

**Alternatives considered**:
- Custom RAG implementation: More control but more maintenance
- LlamaIndex: Good alternative but adds another framework dependency
- Direct vector search: Too low-level, loses langchain benefits

### 3. LangGraph Agent Architecture

**Decision**: Use LangGraph StateGraph for agent workflow orchestration

**Rationale**:
- LangGraph provides state management and conditional routing
- Supports complex workflows (retrieve → generate → validate)
- Easy to add tools and conditional logic
- Good for handling streaming and error cases

**Workflow design**:
```
Start → Retrieve from Knowledge Base → Generate Response → Stream/Return → End
         ↓ (if error)
         Error Handling → User Feedback → End
```

**Alternatives considered**:
- Pure langchain chains: Simpler but less flexible for complex workflows
- Custom state machine: More control but more code to maintain

### 4. Multi-Model Support Strategy

**Decision**: Use langchain's LLM abstraction layer to support multiple models

**Rationale**:
- langchain provides unified interface for different LLM providers
- Easy to switch between models without changing agent code
- Supports DeepSeek (API), Qwen (API), and Ollama (local) through adapters

**Implementation**:
- Create model factory/registry pattern
- Use langchain's ChatOpenAI, ChatOllama, and custom adapters
- Store model configuration in user settings
- Support model switching at runtime

**Model-specific notes**:
- DeepSeek: Use ChatOpenAI adapter with custom endpoint
- Qwen: Use ChatOpenAI adapter or custom adapter
- Ollama: Use langchain's ChatOllama adapter (native support)

### 5. Streaming Response Implementation

**Decision**: Use FastAPI StreamingResponse with Server-Sent Events (SSE) or WebSocket

**Rationale**:
- FastAPI supports async streaming natively
- SSE simpler for one-way streaming (server → client)
- WebSocket better for bidirectional but adds complexity
- langchain supports streaming callbacks

**Implementation approach**:
- Use langchain's StreamingStdOutCallbackHandler or custom callback
- FastAPI endpoint returns StreamingResponse
- Frontend uses EventSource (SSE) or WebSocket client
- Support both streaming and non-streaming modes

**Alternatives considered**:
- Polling: Simple but inefficient
- WebSocket: Better for bidirectional but more complex
- SSE: Good balance for this use case

### 6. File Upload and Processing

**Decision**: Use FastAPI file upload with langchain document loaders

**Rationale**:
- FastAPI handles multipart file uploads efficiently
- langchain provides document loaders for PDF, TXT, DOCX
- Process files asynchronously to avoid blocking
- Store processed chunks in vector database

**Supported formats**:
- PDF: PyPDFLoader (langchain)
- TXT: TextLoader (langchain)
- DOCX: UnstructuredWordDocumentLoader (langchain)

**Processing pipeline**:
1. Upload file to backend
2. Validate file type and size
3. Load document using langchain loader
4. Chunk document (RecursiveCharacterTextSplitter)
5. Generate embeddings
6. Store in vector database
7. Return knowledge base metadata

### 7. Error Handling Strategy

**Decision**: Implement comprehensive error handling with user-friendly messages

**Rationale**:
- User experience requirement (FR-023, FR-024)
- Need to handle model failures, network issues, knowledge base errors
- Provide retry mechanisms for recoverable errors

**Error categories**:
- Model errors: Model unavailable, rate limits, API errors
- Knowledge base errors: Query failures, empty results, import failures
- Network errors: Connection timeouts, streaming interruptions
- Validation errors: Invalid input, file format issues

**Implementation**:
- Use try-catch blocks around critical operations
- Return structured error responses (status code + message)
- Provide retry buttons for recoverable errors
- Log errors for debugging while showing user-friendly messages

### 8. Project Structure and Module Organization

**Decision**: Separate tools/, prompt/, agent/ folders for clear modularity

**Rationale**:
- Follows Constitution Principle III (modular organization)
- Easy to extend with new tools, prompts, or agent logic
- Clear separation of concerns
- Facilitates testing and maintenance

**Module responsibilities**:
- `tools/`: Reusable agent tools (vector search, knowledge base operations)
- `prompt/`: Prompt templates and prompt management
- `agent/`: LangGraph agent implementation and state management
- `api/`: FastAPI routes and request/response models
- `models/`: Pydantic data models
- `services/`: Business logic (knowledge base service, session service)

## Dependencies

### Core Dependencies
- `langchain>=0.1.0`: Core AI framework
- `langgraph>=0.0.20`: Workflow orchestration
- `fastapi>=0.104.0`: REST API framework
- `uvicorn[standard]>=0.24.0`: ASGI server
- `pydantic>=2.0.0`: Data validation
- `python-multipart>=0.0.6`: File upload support

### Vector Database
- `chromadb>=0.4.0`: Primary vector database
- `faiss-cpu>=1.7.4`: Alternative vector database (optional)

### LLM Integrations
- `openai>=1.0.0`: For DeepSeek API (compatible endpoint)
- `langchain-community>=0.0.10`: Community integrations (Ollama, etc.)
- `ollama>=0.1.0`: For local Ollama models

### Document Processing
- `pypdf>=3.17.0`: PDF processing
- `python-docx>=1.0.0`: DOCX processing
- `unstructured>=0.10.0`: Advanced document parsing

### Utilities
- `python-dotenv>=1.0.0`: Environment configuration
- `httpx>=0.25.0`: HTTP client for API calls

### Development
- `pytest>=7.4.0`: Testing framework
- `pytest-asyncio>=0.21.0`: Async test support
- `black>=23.0.0`: Code formatting
- `ruff>=0.1.0`: Linting

## Best Practices

### LangChain Patterns
- Use LCEL (LangChain Expression Language) for chain composition
- Leverage langchain's built-in document loaders and text splitters
- Use langchain's embedding abstractions for model-agnostic embeddings
- Implement custom callbacks for streaming and logging

### LangGraph Patterns
- Define clear state schemas using TypedDict
- Use conditional edges for error handling
- Implement checkpoints for state persistence (if needed)
- Keep nodes focused and testable

### FastAPI Patterns
- Use dependency injection for services
- Implement async endpoints for I/O operations
- Use Pydantic models for request/response validation
- Implement proper error handling with HTTPException
- Use background tasks for long-running operations (file processing)

### Code Organization
- Keep agent logic separate from API layer
- Use dependency injection for testability
- Implement interfaces/abstract classes for extensibility
- Follow single responsibility principle

## Open Questions Resolved

1. ✅ Vector database: ChromaDB selected
2. ✅ RAG pattern: langchain standard RAG chain
3. ✅ Agent architecture: LangGraph StateGraph
4. ✅ Multi-model support: langchain LLM abstraction
5. ✅ Streaming: FastAPI StreamingResponse with SSE
6. ✅ File processing: langchain document loaders
7. ✅ Error handling: Comprehensive strategy defined
8. ✅ Module structure: tools/prompt/agent separation

## Next Steps

- Phase 1: Design data models and API contracts
- Phase 1: Create quickstart guide
- Phase 2: Generate implementation tasks

