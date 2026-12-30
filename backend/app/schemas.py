from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least two characters")
        return cleaned


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    name: str
    email: str


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserUpdateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class DocumentResponse(BaseModel):
    id: str
    name: str
    file_type: str
    size_bytes: int
    status: str
    page_count: int | None = None
    error: str | None = None
    created_at: str | None = None
    retry_count: int = 0
    started_at: str | None = None
    finished_at: str | None = None


