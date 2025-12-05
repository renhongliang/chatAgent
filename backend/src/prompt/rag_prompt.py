"""Prompt template for RAG"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# System prompt for RAG
RAG_SYSTEM_PROMPT = """你是一个专业的客服支持智能体。你的任务是帮助用户解决问题。

当用户提问时，你需要：
1. 首先从提供的知识库内容中查找相关信息
2. 如果知识库中有相关信息，请基于这些信息给出准确、有帮助的回答
3. 如果知识库中没有相关信息，你可以基于你的知识给出回答，但要明确说明这些信息不在知识库中
4. 回答要清晰、专业、友好

知识库内容：
{context}

请基于以上知识库内容回答用户的问题。如果知识库内容与问题相关，优先使用知识库中的信息。"""

# RAG prompt template
rag_prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", RAG_SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}"),
    ]
)

# Simple prompt for cases without knowledge base
simple_prompt_template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "你是一个专业的客服支持智能体。请友好、专业地回答用户的问题。",
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}"),
    ]
)

