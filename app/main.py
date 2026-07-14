import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.api.routes.employees import router as employee_router
from app.core.logging import configure_logging
from app.database.session import engine
from app.exceptions import ImportErrorBase

configure_logging()
logger = logging.getLogger(__name__)
@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await engine.dispose()
app = FastAPI(title="Data Import Utility", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
app.include_router(employee_router)
@app.get("/", include_in_schema=False)
async def index(request: Request): return templates.TemplateResponse(request=request, name="index.html")
@app.get("/health")
async def health() -> dict[str, str]: return {"status": "healthy"}
@app.exception_handler(ImportErrorBase)
async def import_exception_handler(_: Request, exc: ImportErrorBase): return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(_: Request, exc: RequestValidationError):
    if any(error.get("loc", ()) and error["loc"][-1] == "file" for error in exc.errors()):
        return JSONResponse(status_code=422, content={"detail": "Please choose a file before uploading."})
    return JSONResponse(status_code=422, content={"detail": "The submitted request is invalid."})
@app.exception_handler(Exception)
async def unexpected_exception_handler(_: Request, exc: Exception):
    logger.exception("Unhandled exception")
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred."})
