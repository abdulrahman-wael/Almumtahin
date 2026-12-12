from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from .helpers.config import get_settings
from src.routes import base, data

logger = logging.getLogger('favicorn.error')

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        settings = get_settings()
        app.mongo_conn = AsyncMongoClient(settings.MONGODB_URL)
        app.db_client = app.mongo_conn[settings.MONGODB_ASYNCDATABASE]
        await app.db_client.command('ping')
    except Exception as e:
        logger.error(f'Mongo connection error: {e}')
        print('DB connection error')
        exit(1)
    
    yield

    await app.mongo_conn.close()

app = FastAPI(lifespan=lifespan)



app.include_router(base.base_router)
app.include_router(data.data_router)

