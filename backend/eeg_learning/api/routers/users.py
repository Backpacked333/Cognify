from datetime import timedelta
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from eeg_learning.api.dependencies import get_current_user, get_db
from eeg_learning.core.config import get_settings

router = APIRouter(tags=["users"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str


class UserResponse(BaseModel):
    user_id: str
    username: str
    email: str
    full_name: str


class Token(BaseModel):
    access_token: str
    token_type: str


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    settings = get_settings()
    to_encode = data.copy()

    if expires_delta:
        expire = timedelta(minutes=expires_delta.total_seconds() / 60)
    else:
        expire = timedelta(minutes=settings.access_token_expire_minutes)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )
    return encoded_jwt


@router.post("/register", response_model=UserResponse)
async def register_user(user: UserCreate):
    """Register a new user"""
    hashed_password = get_password_hash(user.password)

    user_id = f"user_{user.username}"

    return UserResponse(
        user_id=user_id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
    )


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login and get access token"""
    settings = get_settings()

    if form_data.username == "demo" and form_data.password == "demo":
        access_token = create_access_token(
            data={"sub": form_data.username, "user_id": "demo_user"}
        )
        return Token(access_token=access_token, token_type="bearer")

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        user_id=current_user["user_id"],
        username=current_user["username"],
        email=f"{current_user['username']}@example.com",
        full_name="Demo User",
    )


@router.get("/{user_id}/sessions")
async def get_user_sessions(
    user_id: str, current_user: dict = Depends(get_current_user)
):
    """Get all test sessions for a user"""
    return {"sessions": [], "user_id": user_id}


class StudentCreate(BaseModel):
    name: str
    age: int
    grade_level: int


class StudentResponse(BaseModel):
    id: str
    name: str
    age: int
    grade_level: int


students_db: Dict[str, dict] = {}


@router.get("/students", response_model=List[StudentResponse])
async def get_students():
    """Get all students"""
    return [StudentResponse(**student) for student in students_db.values()]


@router.post("/students", response_model=StudentResponse)
async def create_student(student: StudentCreate):
    """Create a new student"""
    import uuid

    student_id = str(uuid.uuid4())
    student_data = {
        "id": student_id,
        "name": student.name,
        "age": student.age,
        "grade_level": student.grade_level,
    }
    students_db[student_id] = student_data
    return StudentResponse(**student_data)
