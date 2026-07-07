from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, decode_access_token
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse
from app.schemas.common import ApiResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

router = APIRouter(prefix="/auth", tags=["认证"])
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的 token")
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user


@router.post("/register", response_model=ApiResponse[UserResponse])
def register(data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.student_id == data.student_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="该学号已注册")
    user = User(
        student_id=data.student_id,
        name=data.name,
        phone=data.phone,
        email=data.email,
        class_name=data.class_name,
        department=data.department,
        hashed_password=get_password_hash(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ApiResponse(data=UserResponse.from_orm(user))


@router.post("/login", response_model=ApiResponse[TokenResponse])
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.student_id == data.student_id).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="学号或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return ApiResponse(data=TokenResponse(
        access_token=token,
        user=UserResponse.from_orm(user),
    ))


@router.get("/me", response_model=ApiResponse[UserResponse])
def get_me(current_user: User = Depends(get_current_user)):
    return ApiResponse(data=UserResponse.from_orm(current_user))
