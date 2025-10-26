from app.storage.ftp_storage import FTPStorageBackend
from app.storage.storage_type import StorageType
from app.storage.local_storage import LocalStorageBackend
from app.storage.s3_storage import S3StorageBackend
from app.storage.db_storage import DBStorageBackend
# from db_storage import DBStorageBackend   # future
# from ftp_storage import FTPStorageBackend # future

# -------------------------------
# Select active storage backend here
# -------------------------------
STORAGE_TYPE = StorageType.FTP  # Change to StorageType.LOCAL, StorageType.DB, StorageType.FTP

# -------------------------------
# Storage-specific configuration
# -------------------------------
STORAGE_CONFIG = {
    StorageType.LOCAL: {
        "base_dir": "uploads"
    },
    StorageType.S3: {
        "endpoint_url": "http://localhost:9000",
        "bucket": "blobs",
        "access_key": "minioadmin",
        "secret_key": "minioadmin123",
        "region": "us-east-1"
    },
    StorageType.DATABASE: {
        "db_file": "metadata.db"
    },
   
    StorageType.FTP: {
        "host": "localhost",
        "port": 21,
        "username": "ftpuser",
        "password": "ftppassword",
        "base_dir": "/blobs" 
        },
}

# -------------------------------
# Backend class mapping
# -------------------------------
_BACKEND_CLASSES = {
    StorageType.LOCAL: LocalStorageBackend,
    StorageType.S3: S3StorageBackend,
    StorageType.DATABASE: DBStorageBackend,
    StorageType.FTP: FTPStorageBackend
}

# -------------------------------
# Initialize backend automatically
# -------------------------------
_backend_class = _BACKEND_CLASSES.get(STORAGE_TYPE)
if not _backend_class:
    raise Exception(f"No backend implemented for {STORAGE_TYPE}")

# Dynamically pass config parameters to backend constructor
STORAGE_BACKEND = _backend_class(**STORAGE_CONFIG[STORAGE_TYPE])
