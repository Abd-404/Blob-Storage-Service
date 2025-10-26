from enum import Enum

class StorageType(str, Enum):
    LOCAL = "local"
    DATABASE = "database"
    S3 = "s3"
    FTP = "ftp"
