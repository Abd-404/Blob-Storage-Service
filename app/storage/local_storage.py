import os
from app.storage.storage_backend import StorageBackend

class LocalStorageBackend(StorageBackend):
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def _path(self, blob_id: str) -> str:
        return os.path.join(self.base_dir, blob_id)

    def save(self, blob_id: str, data: bytes):
        with open(self._path(blob_id), "wb") as f:
            f.write(data)

    def retrieve(self, blob_id: str) -> bytes:
        path = self._path(blob_id)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Blob '{blob_id}' not found")
        return open(path, "rb").read()
