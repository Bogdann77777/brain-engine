from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import chromadb
import pinecone
import os

class VectorStore(ABC):
    @abstractmethod
    async def store_embedding(
        self, 
        vector_id: str, 
        embedding: List[float], 
        metadata: Dict[str, Any] = None,
        namespace: str = None
    ) -> bool:
        pass
        
    @abstractmethod
    async def search(
        self, 
        embedding: List[float], 
        top_k: int = 5, 
        namespace: str = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        pass
        
    @abstractmethod
    async def delete(self, vector_id: str, namespace: str = None) -> bool:
        pass

class ChromaVectorStore(VectorStore):
    def __init__(self, host: str = "localhost", port: int = 8000, collection_name: str = "brain_engine"):
        self.client = chromadb.HttpClient(host=host, port=port)
        self.collection = self.client.get_or_create_collection(collection_name)
    
    async def store_embedding(self, vector_id: str, embedding: List[float], metadata: Dict[str, Any] = None, namespace: str = None) -> bool:
        try:
            self.collection.add(
                ids=[vector_id],
                embeddings=[embedding],
                metadatas=[metadata or {}]
            )
            return True
        except Exception as e:
            print(f"Chroma Error: {e}")
            return False
    
    async def search(self, embedding: List[float], top_k: int = 5, namespace: str = None, **kwargs) -> List[Dict[str, Any]]:
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k
        )
        return [{"id": id, "score": dist, "metadata": meta}
                for id, dist, meta in zip(results["ids"][0], results["distances"][0], results["metadatas"][0])]
    
    async def delete(self, vector_id: str, namespace: str = None) -> bool:
        try:
            self.collection.delete(ids=[vector_id])
            return True
        except Exception as e:
            print(f"Chroma Delete Error: {e}")
            return False

class PineconeVectorStore(VectorStore):
    def __init__(self, api_key: str = None, environment: str = "us-east-1", index_name: str = "brain-engine"):
        from pinecone import Pinecone, ServerlessSpec

        api_key = api_key or os.getenv("PINECONE_API_KEY")
        self.pc = Pinecone(api_key=api_key)
        
        # Get existing indexes
        existing_indexes = [idx.name for idx in self.pc.list_indexes()]
        
        if index_name not in existing_indexes:
            self.pc.create_index(
                name=index_name,
                dimension=1536,
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region=environment)
            )
        
        self.index = self.pc.Index(index_name)
    
    async def store_embedding(self, vector_id: str, embedding: List[float], metadata: Dict[str, Any] = None, namespace: str = None) -> bool:
        try:
            self.index.upsert(
                vectors=[(vector_id, embedding, metadata or {})],
                namespace=namespace
            )
            return True
        except Exception as e:
            print(f"Pinecone Error: {e}")
            return False
    
    async def search(self, embedding: List[float], top_k: int = 5, namespace: str = None, **kwargs) -> List[Dict[str, Any]]:
        results = self.index.query(
            vector=embedding,
            top_k=top_k,
            namespace=namespace,
            include_metadata=True
        )
        return [{"id": match.id, "score": match.score, "metadata": match.metadata}
                for match in results.matches]
    
    async def delete(self, vector_id: str, namespace: str = None) -> bool:
        try:
            self.index.delete(ids=[vector_id], namespace=namespace)
            return True
        except Exception as e:
            print(f"Pinecone Delete Error: {e}")
            return False