"""历史记录接口"""
from fastapi import APIRouter, Depends, HTTPException, Query
from loguru import logger
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth_utils import get_current_user
from db.models import User, ArticleHistory, OperationLog
from db.mysql_oper import get_db
from db.schemas import HistoryItem, HistoryListResponse, ApiResponse

router = APIRouter()


@router.get("/", response_model=HistoryListResponse)
async def list_history(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 总数
    count_result = await db.execute(
        select(func.count(ArticleHistory.id)).where(ArticleHistory.user_id == user.id)
    )
    total = count_result.scalar() or 0

    # 分页查询
    result = await db.execute(
        select(ArticleHistory)
        .where(ArticleHistory.user_id == user.id)
        .order_by(ArticleHistory.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    items = [
        HistoryItem(
            id=h.id, topic=h.topic, source_urls=h.source_urls or "",
            generated_content=h.generated_content or "",
            style_used=h.style_used or "", similarity_score=h.similarity_score or 0.0,
            created_at=h.created_at,
        )
        for h in result.scalars().all()
    ]
    return HistoryListResponse(total=total, items=items)


@router.get("/{history_id}", response_model=HistoryItem)
async def get_history(
    history_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ArticleHistory).where(
            ArticleHistory.id == history_id,
            ArticleHistory.user_id == user.id,
        )
    )
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(status_code=404, detail="记录不存在")
    return HistoryItem(
        id=h.id, topic=h.topic, source_urls=h.source_urls or "",
        generated_content=h.generated_content or "",
        style_used=h.style_used or "", similarity_score=h.similarity_score or 0.0,
        created_at=h.created_at,
    )


@router.delete("/{history_id}", response_model=ApiResponse)
async def delete_history(
    history_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ArticleHistory).where(
            ArticleHistory.id == history_id,
            ArticleHistory.user_id == user.id,
        )
    )
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(status_code=404, detail="记录不存在")

    await db.delete(h)
    db.add(OperationLog(
        user_id=user.id, action="delete", module="history",
        detail=f"删除历史记录: {history_id}",
    ))
    await db.commit()
    logger.info(f"用户 {user.username} 删除历史记录: {history_id}")
    return ApiResponse(message="删除成功")
