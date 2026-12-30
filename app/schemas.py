from typing import Literal

from pydantic import BaseModel, Field, field_validator

MAX_TEXT_LENGTH = 2000
USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 32
PASSWORD_MIN_LENGTH = 8


class SentimentRequest(BaseModel):
    text: str = Field(..., description="待分析的中文文本，去除首尾空白后长度 1-2000")

    @field_validator("text", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("text")
    @classmethod
    def check_text(cls, value: str) -> str:
        if not value:
            raise ValueError("text 不能为空白文本")
        if len(value) > MAX_TEXT_LENGTH:
            raise ValueError(f"text 长度不能超过 {MAX_TEXT_LENGTH} 个字符")
        return value


class SentimentResponse(BaseModel):
    label: Literal["positive", "negative", "neutral"]
    score: float


class RegisterRequest(BaseModel):
    username: str = Field(
        ..., min_length=USERNAME_MIN_LENGTH, max_length=USERNAME_MAX_LENGTH
    )
    password: str = Field(..., min_length=PASSWORD_MIN_LENGTH)

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class LoginRequest(BaseModel):
    username: str
    password: str

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class UserResponse(BaseModel):
    id: int
    username: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
