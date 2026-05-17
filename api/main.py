from routes import base, books

from fastapi import FastAPI

# Initialize FastAPI app
app = FastAPI(
    title="Products API",
    description="API for managing products using FastAPI and MySQL",
    version="1.0.0"
)

app.include_router(base.router)

# Añadimos prefijo "/books"
app.include_router(books.router, prefix="/books", tags=["Books"])
