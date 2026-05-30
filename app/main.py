from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.cancel import router as cancel_router
import uvicorn
import argparse

app = FastAPI(title="Gamma POC - Cancel Reason Matcher")

# Allow React frontend to call the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cancel_router)

@app.get("/")
def root():
    return {"message": "Gamma POC API is running!"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gamma POC Backend")
    parser.add_argument("--port", type=int, default=8000, help="Port to run the server on")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to run the server on")
    args = parser.parse_args()

    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=True)