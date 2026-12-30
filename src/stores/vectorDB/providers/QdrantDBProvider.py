from qdrant_client import models, QdrantClient
from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMethodEnums
import logging
from typing import List

class QdrantDBProvider(VectorDBInterface):

    def __init__(self, db_path: str, distance_method: str):

        self.client = None
        self.db_path = db_path
        self.distance_method = None

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method = models.Distance.DOT

        self.logger = logging.getLogger(__name__)

    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        self.client = None

    def is_collection_existed(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name=collection_name)
    
    def list_all_collections(self) -> List:
        return self.client.get_collections()
    
    def get_collection_info(self, collection_name: str) -> dict:
        return self.client.get_collection(collection_name=collection_name)
    
    def delete_collection(self, collection_name: str):
        if self.is_collection_existed(collection_name):
            return self.client.delete_collection(collection_name=collection_name)
        
    def create_collection(self, collection_name: str, 
                                embedding_size: int,
                                do_reset: bool = False):
        pass
    
    def insert_one(self, collection_name: str, text: str, vector: list,
                         record_id: str,
                         metadata: dict = None):
        
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new record to non-existing collection: {collection_name}")
            return False
        
        try:
            _ = self.client.upsert(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=record_id,
                        vector=vector,
                        payload={
                            "text": text, "metadata": metadata
                        }
                    )
                ]
            )
        except Exception as e:
            self.logger.error(f"Error while inserting one record: {e}")
            return False

        return True
    
    def insert_many(self, collection_name: str, texts: list, 
                          vectors: list, record_ids: list, metadata: list = None, 
                          batch_size: int = 50):
        
        if metadata is None:
            metadata = [None] * len(vectors)

        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new records to non-existing collection: {collection_name}")
            return False
        
        for i in range(0, len(vectors), batch_size):
            limit = i + batch_size
            batch_vectors = vectors[i:limit]
            batch_texts = texts[i:limit]
            batch_record_ids = record_ids[i:limit]
            batch_metadata = metadata[i:limit]

            points = [
                    models.PointStruct(
                        id=batch_record_ids[x],
                        vector=batch_vectors[x],
                        payload={
                            "text": batch_texts[x], "metadata": batch_metadata[x]
                        }
                    )

                    for x in range(batch_size)
                ]

            try:
                _ = self.client.upsert(
                    collection_name=collection_name,
                    points=points
                )
            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False

            return True
        
    def search_by_vector(self, collection_name: str, vector: list, with_payload: bool=False, limit: int = 5):

        return self.client.query_points(
            collection_name=collection_name,
            query=vector,
            with_payload=True,
            limit=limit
        ).points
