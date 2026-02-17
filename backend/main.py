# uvicorn main:app --reload

from fastapi import FastAPI, HTTPException, Depends
from contextlib import asynccontextmanager
from database import init_db, close_db, get_pool
from fastapi.middleware.cors import CORSMiddleware
from schemas import UserCreate
from auth import hash_password, verify_password, create_access_token, get_current_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("1. Starting up...")
    await init_db()
    print("2. Ready!")

    yield

    print("3. Shutting down...")
    await close_db()
    print("4. Goodbye!")

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/auth/register", status_code=201)
async def register(user: UserCreate):
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("SELECT * FROM users WHERE username = %s", (user.username,))
            if await cursor.fetchone():
                raise HTTPException(status_code=409, detail="Username already exists")

            hashed = hash_password(user.password)

            await cursor.execute(
                "INSERT INTO users (username, hashed_password) VALUES (%s, %s)",
                (user.username, hashed)
            )
            await conn.commit()

    return {"message": "User registered successfully"}

@app.post("/auth/login")
async def login(user: UserCreate):
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("SELECT user_id, username, hashed_password, created_at FROM users WHERE username = %s", (user.username,))
            result = await cursor.fetchone()

            if not result:
                raise HTTPException(status_code=401, detail="Invalid credentials")

            user_id, username, hashed_password, created_at = result

            if not verify_password(user.password, hashed_password):
                raise HTTPException(status_code=401, detail="Invalid credentials")

            token = create_access_token({"sub": username, "user_id": user_id})

            return {"access_token": token, "token_type": "bearer"}

@app.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    pool = get_pool()
    user_id = current_user["user_id"]

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("SELECT username, created_at FROM users WHERE user_id = %s", (user_id,))
            row = await cursor.fetchone()

            if not row:
                raise HTTPException(status_code=404, detail="User not found")

    username, created_at = row
    return {"username": username, "created_at": str(created_at)}

@app.get("/")
def read_root():
    return {"message": "Hello World"}
