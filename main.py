"""Leaphy compiler and minifier backend webservice"""

import asyncio
import base64
import io

from fastapi import FastAPI, HTTPException, File, UploadFile, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from python_minifier import minify

from conf import settings
from deps.cache import code_cache, get_code_cache_key
from deps.mail import send_email
from deps.session import (
    Session,
    compile_sessions,
)
from deps.sketch import (
    install_libraries,
    compile_sketch,
    startup,
    setup_task_platformio_ini,
)
from models import Sketch, PythonProgram, Messages, FeedbackMessage

app = FastAPI(lifespan=startup)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Limit compiler concurrency to prevent overloading the vm
semaphore = asyncio.Semaphore(settings.max_concurrent_tasks)
available_task_ids = list(range(settings.max_concurrent_tasks))


@app.post("/api/compile/cpp")
@app.post("/compile/cpp")
async def compile_cpp(sketch: Sketch, session_id: Session) -> dict[str, str]:
    """Compile code and return the result in HEX format"""
    # Make sure there's no more than X compile requests per user
    compile_sessions[session_id] += 1

    try:
        # Check if this code was compiled before
        cache_key = get_code_cache_key(sketch.model_dump_json())
        if compiled_code := code_cache.get(cache_key):
            # It was -> return cached result
            return compiled_code

        # Nope -> compile and store in cache
        async with semaphore:
            try:
                task_id = available_task_ids.pop(0)
                await setup_task_platformio_ini(task_id)
                await install_libraries(sketch, task_id)
                result = await compile_sketch(sketch, task_id)
                code_cache[cache_key] = result
            finally:
                available_task_ids.insert(0, task_id)
            return result
    finally:
        compile_sessions[session_id] -= 1


@app.post("/api/minify/python")
@app.post("/minify/python")
async def minify_python(program: PythonProgram, session_id: Session) -> PythonProgram:
    """Minify a python program"""
    # Make sure there's no more than X minify requests per user
    compile_sessions[session_id] += 1
    try:
        # Check if this code was minified before
        try:
            code = base64.b64decode(program.source_code).decode()
        except Exception as ex:
            raise HTTPException(
                422, f"Unable to base64 decode program: {str(ex)}"
            ) from ex

        cache_key = get_code_cache_key(code)
        if minified_code := code_cache.get(cache_key):
            # It was -> return cached result
            return minified_code

        # Nope -> minify and store in cache
        async with semaphore:
            try:
                code = minify(code, filename=program.filename, remove_annotations=False)
            except Exception as ex:
                raise HTTPException(
                    422, f"Unable to minify python program: {str(ex)}"
                ) from ex
            program.source_code = base64.b64encode(code.encode())
            code_cache[cache_key] = program
            return program
    finally:
        compile_sessions[session_id] -= 1


@app.post("/api/feedback")
async def feedback(message: FeedbackMessage):
    """Handle feedback"""
    # Send email
    body = f"""Name: {message.name}
Email: {message.email}
Robot: {message.robot}
Board: {message.board}
Libraries: {message.libraries}
Platform: {message.platform}
Message: 
{message.message}
"""
    attachments = []
    if message.uploadLogs:
        attachments.append(
            UploadFile(
                filename="upload-log.txt",
                file=io.BytesIO(message.uploadLogs.encode("utf-8")),
            )
        )
    if message.sketch:
        attachments.append(
            UploadFile(
                filename="program.txt", file=io.BytesIO(message.sketch.encode("utf-8"))
            )
        )

    await send_email(f"Feedback from {message.name}", body, attachments)
    return {"message": "Feedback sent"}
