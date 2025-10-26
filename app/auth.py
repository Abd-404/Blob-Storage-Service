from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.config import SECRET_TOKEN

security = HTTPBearer()  # Enables top-right Authorize button in Swagger

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != SECRET_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    return True
