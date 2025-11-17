from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import websockets
from api.router import matches, momentum, users
from clients import Clients

mongo_client = Clients.get_mongo_client()




@asynccontextmanager
async def lifespan(app: FastAPI):
    await mongo_client.initialize()
    yield
    await mongo_client.close()

app = FastAPI(title="Futstar App API", version="1.0.0", description="API for Futstar application", lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(matches.router)
app.include_router(users.router)
app.include_router(momentum.router)
app.include_router(websockets.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)