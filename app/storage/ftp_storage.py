import os
from ftplib import FTP, error_perm
from app.storage.storage_backend import StorageBackend


class FTPStorageBackend(StorageBackend):
    def __init__(self, host: str, port: int, username: str, password: str, base_dir: str):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.base_dir = base_dir

    def _connect(self):
        ftp = FTP()
        ftp.connect(self.host, self.port)
        ftp.login(self.username, self.password)
        # Enable passive mode for data connections
        ftp.set_pasv(True)
        try:
            ftp.cwd(self.base_dir)
        except error_perm:
            # Directory doesn't exist; create it
            ftp.mkd(self.base_dir)
            ftp.cwd(self.base_dir)
        return ftp

    def _remote_path(self, blob_id: str) -> str:
        # Since we already cwd to base_dir, just return the sanitized blob_id
        # Prevent path traversal by using only the basename
        return os.path.basename(blob_id)

    def save(self, blob_id: str, data: bytes):
        ftp = self._connect()
        try:
            remote_path = self._remote_path(blob_id)
            # FTP requires a file-like object, so use BytesIO
            from io import BytesIO
            bio = BytesIO(data)
            ftp.storbinary(f"STOR {remote_path}", bio)
        finally:
            ftp.quit()

    def retrieve(self, blob_id: str) -> bytes:
        ftp = self._connect()
        try:
            remote_path = self._remote_path(blob_id)
            from io import BytesIO
            bio = BytesIO()
            try:
                ftp.retrbinary(f"RETR {remote_path}", bio.write)
            except error_perm:
                raise FileNotFoundError(f"Blob '{blob_id}' not found on FTP server")
            return bio.getvalue()
        finally:
            ftp.quit()