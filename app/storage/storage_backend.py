from abc import ABC, abstractmethod

from app.database import blob_exists

class StorageBackend(ABC):
    @abstractmethod
    def save(self, blob_id: str, data: bytes):
        """Save the binary data for the given blob_id"""
        pass

    @abstractmethod
    def retrieve(self, blob_id: str) -> bytes:
        """Retrieve the binary data for the given blob_id"""
        pass

    
    def exists(self, blob_id: str) -> bool:
        """
        Default existence check: metadata database
        Can be overridden if backend requires custom check.
        """
        return blob_exists(blob_id)
