"""用户设置接口"""
import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import settings
from core.auth_utils import get_current_user
from db.models import User, UserSetting, OperationLog
from db.mysql_oper import get_db
from db.schemas import UserSettingSchema, ApiResponse

router = APIRouter()


@router.get("/", response_model=UserSettingSchema)
async def get_setting(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(UserSetting).where(UserSetting.user_id == user.id))
    setting = result.scalar_one_or_none()
    if not setting:
        # 创建默认设置
        setting = UserSetting(user_id=user.id)
        db.add(setting)
        await db.commit()
    return UserSettingSchema(
        background_type=setting.background_type,
        background_value=setting.background_value,
        font_family=setting.font_family,
        font_size=setting.font_size,
        theme_color=setting.theme_color,
    )


@router.put("/", response_model=ApiResponse)
async def update_setting(
    req: UserSettingSchema,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(UserSetting).where(UserSetting.user_id == user.id))
    setting = result.scalar_one_or_none()
    if not setting:
        setting = UserSetting(user_id=user.id)
        db.add(setting)

    setting.background_type = req.background_type
    setting.background_value = req.background_value
    setting.font_family = req.font_family
    setting.font_size = req.font_size
    setting.theme_color = req.theme_color

    db.add(OperationLog(
        user_id=user.id, action="update", module="setting",
        detail="更新个性化设置",
    ))
    await db.commit()
    logger.info(f"用户 {user.username} 更新设置")
    return ApiResponse(message="设置已更新")


@router.post("/background/upload", response_model=ApiResponse)
async def upload_background(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 校验文件类型
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        return ApiResponse(code=400, message="仅支持 JPG/PNG/WebP 格式")

    # 保存文件
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(settings.UPLOAD_DIR, filename)

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    # 更新设置
    result = await db.execute(select(UserSetting).where(UserSetting.user_id == user.id))
    setting = result.scalar_one_or_none()
    if not setting:
        setting = UserSetting(user_id=user.id)
        db.add(setting)
    setting.background_type = "custom"
    setting.background_value = f"/uploads/{filename}"

    db.add(OperationLog(
        user_id=user.id, action="upload", module="setting",
        detail=f"上传背景图片: {filename}",
    ))
    await db.commit()
    logger.info(f"用户 {user.username} 上传背景图片: {filename}")
    return ApiResponse(message="上传成功", data={"url": f"/uploads/{filename}"})
