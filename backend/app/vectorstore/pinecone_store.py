import logging
from typing import List
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from app.config.settings import settings

logger = logging.getLogger(__name__)

class VectorStoreService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.OPENAI_API_KEY if settings.OPENAI_API_KEY else "flag-mock"
        )
        self.index_name = settings.PINECONE_INDEX

    async def upsert_documents(self, documents: List[Document]):
        """
        Upserts documents into Pinecone.
        """
        if not documents:
            return

        if not settings.PINECONE_API_KEY or not settings.OPENAI_API_KEY:
            logger.warning("Missing API Keys (Pinecone/OpenAI). Skipping actual vector ingestion.")
            return

        try:
            # Note: PineconeVectorStore.from_documents handles the upsert
            # We use from_existing_index usually, but here we can just add_documents
            docsearch = PineconeVectorStore.from_existing_index(
                index_name=self.index_name,
                embedding=self.embeddings
            )
            # This is synchronous in standard LangChain impl unless utilizing async variants
            # For now we run it directly or offload. Langchain newly supports async methods.
            await docsearch.aadd_documents(documents)
            logger.info(f"Upserted {len(documents)} documents to Pinecone.")
        except Exception as e:
            logger.error(f"Failed to upsert to Pinecone: {e}")

    async def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        """
        Retrieves top-k similar documents.
        """
        if not settings.PINECONE_API_KEY:
            logger.warning("No Pinecone API Key. Returning empty list.")
            return []
            
        try:
            docsearch = PineconeVectorStore.from_existing_index(
                index_name=self.index_name,
                embedding=self.embeddings
            )
            return await docsearch.asimilarity_search(query, k=k)
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []

