from langchain_community.document_loaders import DirectoryLoader, PyMuPDFLoader
from pathlib import Path
from fastapi import Request, HTTPException, status, Header, Depends, UploadFile, File
from backend.db import get_db
import jwt
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session
from backend.settings import settings
from backend.data_tables import UserModel
from jwt.exceptions import ExpiredSignatureError



# ============================= Token sender ============================================
def is_auth_func(request: Request, db: Session = Depends(get_db), header: str = Header(...)):
    try:
        token = request.headers.get("header")
        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token not found.")

        # Decode the JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        
        # Check if the user exists in the database
        user = db.query(UserModel).filter(UserModel.user_name == username).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return user
    
    except ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired.")

    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is invalid.")