from fastapi import FastAPI

from api.router import matches, users, momentum

app = FastAPI(title="Futstar App API", version="1.0.0", description="API for Futstar application")


app.include_router(matches.router)
app.include_router(users.router)
app.include_router(momentum.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)