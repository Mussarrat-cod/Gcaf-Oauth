from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.responses import RedirectResponse, HTMLResponse, JSONResponse
from fastapi.security import OAuth2AuthorizationCodeBearer
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt, JWTError
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from typing import Optional
import requests
from datetime import datetime, timedelta
from csv_utils import user_manager, User

# Load environment variables
load_dotenv()

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 settings
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = "http://localhost:8000/auth/google/callback"
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

# Token model
class Token(BaseModel):
    access_token: str
    token_type: str

# User model
class User(BaseModel):
    email: str
    name: Optional[str] = None

# Google OAuth endpoints
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USER_INFO = "https://www.googleapis.com/oauth2/v3/userinfo"

# OAuth2 scheme
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=GOOGLE_AUTH_URL,
    tokenUrl=GOOGLE_TOKEN_URL,
)

# Routes
@app.get("/")
async def home():
    return {"message": "Welcome to the Google OAuth2.0 Authentication Service"}

@app.get("/login-success")
async def login_success(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=400, detail="Invalid token")
        
        return {
            "message": "Login successful",
            "email": email,
            "access_token": token,
            "token_type": "bearer"
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/login/google")
async def login_google():
    # Redirect to Google's OAuth 2.0 server
    return RedirectResponse(
        f"{GOOGLE_AUTH_URL}?client_id={GOOGLE_CLIENT_ID}&"
        f"redirect_uri={GOOGLE_REDIRECT_URI}&"
        "response_type=code&"
        "scope=openid%20email%20profile&"
        "access_type=offline",
        status_code=status.HTTP_302_FOUND
    )

@app.get("/auth/google/callback")
async def auth_google_callback(code: str):
    # Exchange the authorization code for tokens
    token_data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code"
    }
    
    # Get tokens from Google
    token_response = requests.post(GOOGLE_TOKEN_URL, data=token_data)
    tokens = token_response.json()
    
    if "error" in tokens:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to obtain access token from Google"
        )
    
    # Get user info from Google
    user_info = requests.get(
        GOOGLE_USER_INFO,
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    ).json()
    
    # Check if user exists in CSV
    email = user_info.get('email')
    name = user_info.get('name', '')
    
    # Check if user is registered
    if not user_manager.user_exists(email):
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"message": "User not registered"}
        )
    
    # Create JWT token
    access_token = create_access_token(data={"sub": email})
    
    # Redirect to success page with token
    response = RedirectResponse(
        url=f"/login-success?token={access_token}",
        status_code=status.HTTP_303_SEE_OTHER
    )
    return response

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # Here you would typically fetch the user from your database
    # For now, we'll return a simple user object
    return User(email=email)

@app.get("/protected-route")
async def protected_route(current_user: User = Depends(get_current_user)):
    return {"message": f"Hello {current_user.email}, you are authenticated!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
