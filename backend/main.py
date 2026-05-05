from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.routers.convert import router as convert_router
from backend.routers.files import router as files_router
from backend.routers.jobs import router as jobs_router
from backend.security import SecurityError

app = FastAPI(title="Legal Document Converter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(SecurityError)
async def security_exception_handler(request: Request, exc: SecurityError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "code": exc.code},
    )


app.include_router(files_router, prefix="/api")
app.include_router(convert_router, prefix="/api")
app.include_router(jobs_router, prefix="/api")
