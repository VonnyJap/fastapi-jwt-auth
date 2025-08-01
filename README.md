# FastAPI JWT Auth API

This is a minimal FastAPI example demonstrating how to implement:

- ✅ JWT-based Authentication and Authorization
- 🔐 API key generation for human users
- 🆔 Client ID/Secret for services
- 🔄 Token issuance with role and scope-based access

## 🏗️ Features

- `/generate-api-key`: Register a user and generate an API key
- `/generate-client`: Register a machine-to-machine client
- `/auth/login`: Log in with username/password and get a JWT
- `/auth/apikey`: Exchange API key for JWT
- `/auth/client-token`: Exchange client ID/secret for JWT
- `/user/profile`: Protected endpoint for users
- `/admin/dashboard`: Protected endpoint requiring specific scope

---

## 📦 Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## 🚀 Run

```bash
uvicorn main:app --reload
```

---

## 🔑 Sample Usage

### 1. Register a new user with API key
```bash
curl -X POST http://localhost:8000/generate-api-key \
     -H "Content-Type: application/json" \
     -d '{"username": "alice", "password": "secret123"}'
```

### 2. Log in with username/password to get JWT
```bash
curl -X POST http://localhost:8000/auth/login \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=alice&password=secret123"
```

### 3. Use API key to get JWT
```bash
curl -X GET http://localhost:8000/auth/apikey \
     -H "x-api-key: YOUR_API_KEY"
```

### 4. Register a machine client
```bash
curl -X POST http://localhost:8000/generate-client \
     -H "Content-Type: application/json" \
     -d '{"name": "internal-svc"}'
```

### 5. Use client ID/secret to get JWT
```bash
curl -X POST http://localhost:8000/auth/client-token \
     -H "Content-Type: application/json" \
     -d '{"client_id": "abc...", "client_secret": "xyz..."}'
```

---

## 🐳 Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 📄 requirements.txt

```
fastapi
uvicorn
python-jose
passlib[bcrypt]
```

---

## 🔐 JWT Claims
Each token contains:

```json
{
  "sub": "username or client_id",
  "role": "user" or "machine",
  "scopes": ["user:read", "admin:read"],
  "iat": 1690000000,
  "exp": 1690003600
}
```

Use these claims for authorization decisions.

---

## 🧹 To Do
- [ ] Store users/clients in real database
- [ ] Add refresh token endpoint
- [ ] Rotate API keys and secrets
- [ ] Add OAuth2 support (optional)

---

MIT License
