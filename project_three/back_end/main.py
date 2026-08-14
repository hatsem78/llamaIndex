from functools import lru_cache
from typing import Union

import uvicorn
from fastapi import FastAPI, Depends
from fastapi.responses import PlainTextResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware.cors import CORSMiddleware

from config.config import Settings, get_logger
from routers.endpoint import router

app = FastAPI()

logger = get_logger('main')

app.include_router(router)

# CORS configuration, needed for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# global http exception handler, to handle errors
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    message = 'Request Validation Error: '
    logger.error(f'{message} exc {str(exc.detail)}')
    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)

@lru_cache()
def get_settings():
    return Settings()

@app.get("/")
def read_root(settings: Settings = Depends(get_settings)):
    # print the app_name configuration
    print(settings.app_name)
    return "Hello PDF World"

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8003, timeout_keep_alive=0)