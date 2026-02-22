import asyncio

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import asynccontextmanager
from models import RegisterClientRequest, AllowResponse
from limiter import InMemoryRateLimiter


rate_limiter = InMemoryRateLimiter()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Perform any startup tasks here (if needed)
    print("Bipin: Starting up the application...")
    async def cleanup_inactive_clients():
        while True:
            await asyncio.sleep(60)   
            rate_limiter.cleanup_inactive_clients()  

    asyncio.create_task(cleanup_inactive_clients())

    yield
    # Perform any shutdown tasks here (if needed)
    print("Bipin: Shutting down the application...")

app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {"Hello": "Bipin Jethwani"}

@app.post("/clients")
def create_client(request: RegisterClientRequest):
    rate_limiter.register_client(request.clientId, request.limitPerMinute)
    return {"message": "Client created successfully"}


@app.get("/allow/{client_id}")
def allow_client(client_id: str):
    if not rate_limiter.is_client_registered(client_id):
        raise HTTPException(status_code=404, detail="Client not registered")
    
    allowed = rate_limiter.allow_request(client_id)
    return {"allowed": allowed}