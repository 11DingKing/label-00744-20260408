"""认证接口"""
from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth_utils import hash_password, verify_password, create_token, get_current_user
from db.models import User, OperationLog
from db.mysql_oper import get_db
from db.schemas import RegisterRequest, LoginRequest, TokenResponse, UserInfo

router = APIRouter()


@router.post("/register", response_model=TokenResponse)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == req.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
        nickname=req.nickname or req.username,
    )
    db.add(user)
    await db.flush()

    # 记录操作日志
    db.add(OperationLog(user_id=user.id, action="register", module="auth", detail=f"用户注册: {req.username}"))
    await db.commit()

    token = create_token(user.id, user.username)
    logger.info(f"用户注册成功: {req.username}")
    return TokenResponse(access_token=token, nickname=user.nickname)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_token(user.id, user.username)
    db.add(OperationLog(user_id=user.id, action="login", module="auth", detail="用户登录"))
    logger.info(f"用户登录: {user.username}")
    return TokenResponse(access_token=token, nickname=user.nickname)


@router.get("/me", response_model=UserInfo)
async def get_me(user: User = Depends(get_current_user)):
    return UserInfo(
        id=user.id,
        username=user.username,
        nickname=user.nickname,
        avatar=user.avatar,
        created_at=user.created_at,
    )
