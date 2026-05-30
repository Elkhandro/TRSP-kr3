
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

app = FastAPI(title="Задание 6.1 — Basic Auth")

security = HTTPBasic()

FAKE_USERS = {
    "admin": "secret123",
    "user1": "mypassword",
}


def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
   
    username = credentials.username
    password = credentials.password

    
    if username not in FAKE_USERS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            
            headers={"WWW-Authenticate": "Basic"},
        )

    
    if FAKE_USERS[username] != password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )

    return username



@app.get("/login")
def login(username: str = Depends(verify_credentials)):
    return {"message": "You got my secret, welcome", "user": username}
