# Blob Storage Service

A simple object storage service with multiple backend support (S3, database, local filesystem, FTP) and REST API endpoints for storing and retrieving blobs. Designed with pluggable storage backends, metadata tracking, and token-based authentication.

---

## 🎯 Features

- Store and retrieve blobs using a unique ID
- Multiple storage backends:
  - Amazon S3 compatible (MinIO, AWS S3, Digital Ocean Spaces)
  - Local file system
  - Database table
  - FTP server (bonus)
- Metadata tracking:
  - `id`
  - `size` in bytes
  - `created_at` timestamp (UTC)
  - `storage_type`
- Bearer token authentication
- Base64-encoded binary data input/output
- Configurable storage backend

---

## 🛠 Installation

1. Clone the repository:

```
git clone https://github.com/yourusername/blob-storage-service.git
cd blob-storage-service
```

2. Create a virtual environment and activate it:

```
python -m venv venv
source venv/bin/activate # Linux/Mac
venv\Scripts\activate # Windows
```

3. Install dependencies

```
pip install -r requirements.txt
```

4. Create a .env file with your token

```
BLOB_API_TOKEN=your_secret_token
```

## ⚙️ Configuration

Set your storage backend and backend-specific settings in app/settings.py:

## 🚀 Running the Server

```
uvicorn app.main:app --reload
```

The API will be available at http://127.0.0.1:8000.
Open http://127.0.0.1:8000/docs for the interactive Swagger UI.

## 📦 API Endpoints

### Store a blob

```
POST /v1/blobs
```

#### Request Body (JSON)

```
{
  "id": "unique_blob_id",
  "data": "BASE64_ENCODED_DATA"
}
```

#### Response

```
{
  "message": "Blob 'unique_blob_id' stored successfully using local backend."
}
```

### Retrieve a blob

```
GET /v1/blobs/{id}
```

#### Response

```
{
  "id": "unique_blob_id",
  "data": "BASE64_ENCODED_DATA",
  "size": 27,
  "created_at": "2023-01-22T21:37:55Z",
  "storage_type": "local"
}
```

## 🔒 Authentication

- All endpoints require a Bearer token in the header:
- The token is defined in .env as BLOB_API_TOKEN.
