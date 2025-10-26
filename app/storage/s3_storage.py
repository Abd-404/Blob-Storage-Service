# s3_storage.py
import requests
import hashlib
import hmac
from datetime import datetime
from app.storage.storage_backend import StorageBackend
from app.database import blob_exists

class S3StorageBackend(StorageBackend):
    def __init__(self, endpoint_url, bucket, access_key, secret_key, region="us-east-1"):
        self.endpoint = endpoint_url.rstrip("/")
        self.bucket = bucket
        self.access_key = access_key
        self.secret_key = secret_key
        self.region = region
        self.service = "s3"

    # -----------------------------
    # Helpers for SigV4 signing
    # -----------------------------
    def _sign(self, key, msg):
        return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()

    def _get_signature_key(self, date_stamp):
        k_date = self._sign(("AWS4" + self.secret_key).encode("utf-8"), date_stamp)
        k_region = self._sign(k_date, self.region)
        k_service = self._sign(k_region, self.service)
        k_signing = self._sign(k_service, "aws4_request")
        return k_signing

    def _get_headers(self, method, blob_id, payload=b""):
        t = datetime.utcnow()
        amz_date = t.strftime("%Y%m%dT%H%M%SZ")
        date_stamp = t.strftime("%Y%m%d")
        canonical_uri = f"/{self.bucket}/{blob_id}"
        canonical_querystring = ""
        payload_hash = hashlib.sha256(payload).hexdigest()
        canonical_headers = f"host:{self.endpoint.replace('http://','').replace('https://','')}\nx-amz-content-sha256:{payload_hash}\nx-amz-date:{amz_date}\n"
        signed_headers = "host;x-amz-content-sha256;x-amz-date"
        canonical_request = f"{method}\n{canonical_uri}\n{canonical_querystring}\n{canonical_headers}\n{signed_headers}\n{payload_hash}"

        algorithm = "AWS4-HMAC-SHA256"
        credential_scope = f"{date_stamp}/{self.region}/{self.service}/aws4_request"
        string_to_sign = f"{algorithm}\n{amz_date}\n{credential_scope}\n{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"

        signing_key = self._get_signature_key(date_stamp)
        signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

        authorization_header = (
            f"{algorithm} Credential={self.access_key}/{credential_scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}"
        )

        headers = {
            "x-amz-date": amz_date,
            "x-amz-content-sha256": payload_hash,
            "Authorization": authorization_header
        }
        return headers

    # -----------------------------
    # Save (PUT object)
    # -----------------------------
    def save(self, blob_id: str, data: bytes):
        url = f"{self.endpoint}/{self.bucket}/{blob_id}"
        headers = self._get_headers("PUT", blob_id, data)
        r = requests.put(url, data=data, headers=headers)
        if r.status_code not in (200, 201):
            raise Exception(f"S3 upload failed: {r.status_code} {r.text}")

    # -----------------------------
    # Retrieve (GET object)
    # -----------------------------
    def retrieve(self, blob_id: str) -> bytes:
        url = f"{self.endpoint}/{self.bucket}/{blob_id}"
        headers = self._get_headers("GET", blob_id)
        r = requests.get(url, headers=headers)
        if r.status_code != 200:
            raise FileNotFoundError(f"Blob '{blob_id}' not found in S3 bucket")
        return r.content

    # -----------------------------
    # Exists (HEAD request)
    # -----------------------------
    def exists(self, blob_id: str) -> bool:
        if blob_exists(blob_id):
            return True
        url = f"{self.endpoint}/{self.bucket}/{blob_id}"
        headers = self._get_headers("HEAD", blob_id)
        r = requests.head(url, headers=headers)
        return r.status_code == 200
