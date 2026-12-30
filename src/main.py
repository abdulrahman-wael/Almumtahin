from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from .helpers.config import get_settings
from src.routes import base, data
from src.stores.llm.LLMProviderFactory import LLMProviderFactory
from src.stores.vectorDB.VectorDBProviderFactory import VectorDBFactory

logger = logging.getLogger("favicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.mongo_conn = None
    try:
        settings = get_settings()
        app.mongo_conn = AsyncMongoClient(settings.MONGODB_URL)
        app.db_client = app.mongo_conn[settings.MONGODB_ASYNCDATABASE]
        await app.db_client.command("ping")

        llm_provider_factory = LLMProviderFactory(settings)

        generation_client = llm_provider_factory.create(provider=settings.GENERATION_BACKEND)
        if generation_client is None:
            raise RuntimeError(f"Unsupported generation backend: {settings.GENERATION_BACKEND}")

        embedding_client = llm_provider_factory.create(provider=settings.EMBEDDING_BACKEND)
        if embedding_client is None:
            raise RuntimeError(f"Unsupported embedding backend: {settings.EMBEDDING_BACKEND}")

        generation_client.set_generation_model(settings.GENERATION_MODEL_ID)
        embedding_client.set_embedding_model(
            settings.EMBEDDING_MODEL_ID,
            settings.EMBEDDING_MODEL_SIZE,
        )

        app.state.generation_client = generation_client
        app.state.embedding_client = embedding_client

        vectordb_provider_factory = VectorDBFactory(settings)

        app.state.vectordb = vectordb_provider_factory.create(settings.VECTORDB)
    
    except Exception:
        logger.exception("Startup error")
        if app.mongo_conn is not None:
            await app.mongo_conn.close()
        raise

    
    yield

    
    if app.mongo_conn is not None:
        await app.mongo_conn.close()


app = FastAPI(lifespan=lifespan)


app.include_router(base.base_router)
app.include_router(data.data_router)
