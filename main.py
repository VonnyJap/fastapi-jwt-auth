from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext
import uuid

app = FastAPI()

# Secret key and hashing
SECRET_KEY = "your-super-secret-key"
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory "databases"
users_db = {}           # {username: {"password_hash": ..., "api_key": ...}}
clients_db = {}         # {client_id: {"secret": ..., "scopes": [...]}}

# JWT creation helper
def create_jwt(subject: str, role: str, scopes: list[str] = []):
    payload = {
        "sub": subject,
        "role": role,
        "scopes": scopes,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# 1️⃣ Generate API key for user
@app.post("/generate-api-key")
def generate_api_key(username: str, password: str):
    if username in users_db:
        raise HTTPException(status_code=400, detail="User exists")
    api_key = str(uuid.uuid4())
    users_db[username] = {
        "password_hash": pwd_context.hash(password),
        "api_key": api_key
    }
    return {"username": username, "api_key": api_key}

# 2️⃣ Generate client ID and secret
@app.post("/generate-client")
def generate_client(name: str):
    client_id = str(uuid.uuid4())
    client_secret = str(uuid.uuid4())
    clients_db[client_id] = {
        "secret": client_secret,
        "scopes": ["read", "write"]
    }
    return {"client_id": client_id, "client_secret": client_secret}

# 3️⃣ User login with username/password to get JWT
@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_jwt(subject=form_data.username, role="user", scopes=["user:read"])
    return {"access_token": token, "token_type": "bearer"}

# 4️⃣ API Key-based authentication (for human users)
@app.get("/auth/apikey")
def auth_with_api_key(x_api_key: str = Header(...)):
    for username, user in users_db.items():
        if user["api_key"] == x_api_key:
            token = create_jwt(subject=username, role="user", scopes=["user:read"])
            return {"access_token": token}
    raise HTTPException(status_code=401, detail="Invalid API key")

# 5️⃣ Authenticate service with client_id/secret to get JWT
@app.post("/auth/client-token")
def client_token(client_id: str, client_secret: str):
    client = clients_db.get(client_id)
    if not client or client["secret"] != client_secret:
        raise HTTPException(status_code=401, detail="Invalid client credentials")
    token = create_jwt(subject=client_id, role="machine", scopes=client["scopes"])
    return {"access_token": token, "token_type": "bearer"}


from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload  # contains sub, role, scopes, etc.
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/user/profile")
def get_user_profile(user=Depends(get_current_user)):
    if user["role"] != "user":
        raise HTTPException(status_code=403, detail="Forbidden")
    return {"message": f"Hello {user['sub']}, this is your profile."}

@app.get("/admin/dashboard")
def get_admin_dashboard(user=Depends(get_current_user)):
    if "admin:read" not in user.get("scopes", []):
        raise HTTPException(status_code=403, detail="Insufficient scope")
    return {"message": "Welcome to the admin dashboard"}

