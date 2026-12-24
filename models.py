"""FastAPI models"""

from typing import Annotated

from pydantic import BaseModel, Field
from pydantic import HttpUrl

# Regex match to (hopefully) prevent weird CLI injection issues
# (author/)package@version or a (git) URL
Library = (
    Annotated[
        str,
        Field(
            pattern=r"^[a-zA-Z0-9_ \.\-]+(/[a-zA-Z0-9_ \.\-]+)?(@[a-zA-Z0-9_\.\-]+)?$"
        ),
    ]
    | HttpUrl
)


class Sketch(BaseModel):
    """Model representing a arduino Sketch"""

    source_code: str
    board: str
    libraries: list[Library] = []


class PythonProgram(BaseModel):
    """Model representing a python program"""

    source_code: bytes  # Base64 encoded program
    filename: str = ""


class FeedbackMessage(BaseModel):
    """Model representing a feedback message"""

    name: str = Field(max_length=100)
    email: str = Field(max_length=254)
    message: str = Field(max_length=10000)
    robot: str = Field(max_length=100)
    board: str | None = Field(default=None, max_length=100)
    libraries: list[Library] | None = Field(default=None, max_length=50)
    uploadLogs: str | None = Field(default=None, max_length=100000)
    sketch: str | None = Field(default=None, max_length=100000)
    platform: str | None = Field(default=None, max_length=100)
