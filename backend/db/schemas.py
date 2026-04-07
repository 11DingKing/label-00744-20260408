"""Pydantic 数据模型"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ---- Auth ----
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)
    nickname: str = Field(default="", max_length=64)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nickname: str = ""


class UserInfo(BaseModel):
    id: int
    username: str
    nickname: str
    avatar: str
    created_at: datetime


# ---- Article ----
class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=256, description="文章主题")
    source_urls: List[str] = Field(default=[], description="参考网站URL列表")
    style_id: Optional[int] = Field(default=None, description="风格模型ID")


class GenerateResponse(BaseModel):
    article_id: int
    topic: str
    content: str
    style_used: str
    similarity_score: float
    style_match_score: float = Field(default=0.0, description="风格匹配度（0~1），≥0.90 表示风格高度匹配")


class CrawlRequest(BaseModel):
    url: str = Field(..., min_length=10, max_length=1024, description="目标网站URL")
    category: str = Field(default="general", max_length=64)


class CrawlResponse(BaseModel):
    doc_id: int
    title: str
    content_preview: str
    status: str


class StyleItem(BaseModel):
    id: int
    style_name: str
    style_features: Optional[str] = None
    sample_sentences: Optional[str] = None


# ---- Setting ----
class UserSettingSchema(BaseModel):
    background_type: str = Field(default="preset")
    background_value: str = Field(default="default")
    font_family: str = Field(default="Noto Serif SC")
    font_size: int = Field(default=16, ge=12, le=24)
    theme_color: str = Field(default="#8B4513")


# ---- History ----
class HistoryItem(BaseModel):
    id: int
    topic: str
    source_urls: str
    generated_content: str
    style_used: str
    similarity_score: float
    created_at: datetime


class HistoryListResponse(BaseModel):
    total: int
    items: List[HistoryItem]


# ---- Common ----
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None
