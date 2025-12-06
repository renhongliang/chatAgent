"""Document processing pipeline for knowledge bases"""

import logging
from pathlib import Path
from typing import List, Optional
from uuid import UUID

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from src.lib.embeddings import embedding_model
from src.lib.errors import KnowledgeBaseError
from src.lib.vector_db import vector_db

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Document processing pipeline"""

    def __init__(self):
        """Initialize document processor"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

    def process_file(
        self,
        file_path: Path,
        knowledge_base_id: UUID,
        file_type: str,
    ) -> dict:
        """
        Process a file and store in vector database

        Args:
            file_path: Path to the file
            knowledge_base_id: Knowledge base ID
            file_type: File type (pdf, txt, docx, md)

        Returns:
            dict with processing results (document_count, chunk_count, etc.)
        """
        try:
            # Load document based on file type
            if file_type == "pdf":
                documents = self._load_pdf(file_path)
            elif file_type == "txt":
                documents = self._load_txt(file_path)
            elif file_type == "docx":
                documents = self._load_docx(file_path)
            elif file_type == "md":
                documents = self._load_md(file_path)
            else:
                raise KnowledgeBaseError(f"Unsupported file type: {file_type}")

            if not documents:
                raise KnowledgeBaseError("No content extracted from file")

            # Check if documents have content
            total_content = "".join([doc.page_content.strip() for doc in documents])
            if not total_content:
                raise KnowledgeBaseError("File contains no text content (empty or whitespace only)")

            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            logger.info(f"Split {len(documents)} documents into {len(chunks)} chunks")

            # Check if chunks are empty after splitting
            if not chunks or len(chunks) == 0:
                # If splitting resulted in no chunks, try to use the original documents
                # This can happen if the content is too short or all whitespace
                logger.warning(f"No chunks after splitting, using original documents")
                chunks = documents
                # Filter out empty documents
                chunks = [chunk for chunk in chunks if chunk.page_content.strip()]
                
                if not chunks:
                    raise KnowledgeBaseError("No valid content after processing (content may be too short or empty)")

            # Filter out empty chunks before processing
            valid_chunks = [chunk for chunk in chunks if chunk.page_content.strip()]
            if not valid_chunks:
                raise KnowledgeBaseError("No valid content after processing (content may be too short or empty)")

            # Generate embeddings for valid chunks only
            texts = [chunk.page_content for chunk in valid_chunks]
            if not texts:
                raise KnowledgeBaseError("No valid text content to embed")
                
            embeddings = embedding_model.embed_documents(texts)
            
            # Ensure embeddings are not empty
            if not embeddings or len(embeddings) == 0:
                raise KnowledgeBaseError("Failed to generate embeddings (empty result)")
            
            # Ensure texts and embeddings have the same length
            if len(texts) != len(embeddings):
                logger.error(f"Mismatch: {len(texts)} texts but {len(embeddings)} embeddings")
                raise KnowledgeBaseError("Text and embedding count mismatch")

            # Store in vector database
            collection_name = f"kb_{knowledge_base_id}"
            collection = vector_db.get_or_create_collection(
                name=collection_name,
                metadata={"knowledge_base_id": str(knowledge_base_id)},
            )

            # Get existing chunk count to avoid ID conflicts
            # This ensures new chunks are appended, not overwriting existing ones
            existing_count = collection.count()
            logger.info(f"Existing chunks in collection: {existing_count}")

            # Prepare metadata (only for valid chunks)
            # Start chunk_index from existing_count to avoid ID conflicts
            metadatas = []
            ids = []
            for idx, chunk in enumerate(valid_chunks):
                metadata = chunk.metadata.copy()
                metadata["knowledge_base_id"] = str(knowledge_base_id)
                metadata["chunk_index"] = existing_count + idx  # Start from existing count
                metadata["file_name"] = file_path.name if hasattr(file_path, 'name') else str(file_path)
                metadatas.append(metadata)
                # Use existing_count + idx to ensure unique IDs
                ids.append(f"{knowledge_base_id}_{existing_count + idx}")

            # Ensure all lists have the same length
            if not all(len(lst) == len(texts) for lst in [texts, embeddings, metadatas, ids]):
                logger.error(f"Length mismatch: texts={len(texts)}, embeddings={len(embeddings)}, metadatas={len(metadatas)}, ids={len(ids)}")
                raise KnowledgeBaseError("Data structure mismatch")

            if texts and embeddings:
                collection.add(
                    documents=texts,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids,
                )
                logger.info(f"Added {len(ids)} new chunks to collection (total: {collection.count()})")
            else:
                raise KnowledgeBaseError("No valid content to store in vector database")

            logger.info(
                f"Processed {len(valid_chunks)} chunks for knowledge base {knowledge_base_id}"
            )

            return {
                "document_count": len(documents),
                "chunk_count": len(valid_chunks),
                "status": "ready",
            }

        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            raise KnowledgeBaseError(f"Failed to process file: {str(e)}")

    def _load_pdf(self, file_path: Path) -> List:
        """Load PDF file"""
        try:
            loader = PyPDFLoader(str(file_path))
            documents = loader.load()
            return documents
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            raise KnowledgeBaseError(f"Failed to load PDF: {str(e)}")

    def _load_txt(self, file_path: Path) -> List:
        """Load TXT file"""
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            documents = loader.load()
            return documents
        except Exception as e:
            logger.error(f"Error loading TXT {file_path}: {e}")
            raise KnowledgeBaseError(f"Failed to load TXT: {str(e)}")

    def _load_docx(self, file_path: Path) -> List:
        """Load DOCX file"""
        try:
            # Use python-docx to extract text
            from docx import Document

            doc = Document(file_path)
            text_content = "\n".join([paragraph.text for paragraph in doc.paragraphs])

            # Create a simple document object compatible with langchain
            from langchain_core.documents import Document as LangchainDocument

            return [
                LangchainDocument(
                    page_content=text_content,
                    metadata={"source": str(file_path), "file_type": "docx"},
                )
            ]
        except ImportError:
            raise KnowledgeBaseError("python-docx is required for DOCX files")
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            raise KnowledgeBaseError(f"Failed to load DOCX: {str(e)}")

    def _load_md(self, file_path: Path) -> List:
        """Load Markdown file"""
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            documents = loader.load()
            # Update metadata to indicate markdown file type
            for doc in documents:
                doc.metadata["file_type"] = "md"
            return documents
        except Exception as e:
            logger.error(f"Error loading MD {file_path}: {e}")
            raise KnowledgeBaseError(f"Failed to load MD: {str(e)}")


# Global document processor instance
document_processor = DocumentProcessor()

