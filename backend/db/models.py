"""数据库模型"""
from datetime import datetime

from sqlalchemy import Column, BigInteger, String, Text, Integer, DateTime, Float, SmallInteger

from db.mysql_oper import Base


class User(Base):
    __tablename__ = "user"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    nickname = Column(String(64), default="")
    avatar = Column(String(512), default="")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class UserSetting(Base):
    __tablename__ = "user_setting"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    background_type = Column(String(32), default="preset")
    background_value = Column(String(512), default="default")
    font_family = Column(String(64), default="Noto Serif SC")
    font_size = Column(Integer, default=16)
    theme_color = Column(String(32), default="#8B4513")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class ReferenceDoc(Base):
    __tablename__ = "reference_doc"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    source_url = Column(String(1024), nullable=False)
    title = Column(String(256), default="")
    content = Column(Text)
    style_features = Column(Text)
    category = Column(String(64), default="general")
    crawled_at = Column(DateTime, default=datetime.now)
    status = Column(SmallInteger, default=1)


class OutputRule(Base):
    __tablename__ = "output_rule"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    rule_name = Column(String(128), nullable=False)
    rule_content = Column(Text, nullable=False)
    rule_type = Column(String(32), default="style")
    is_active = Column(SmallInteger, default=1)
    created_at = Column(DateTime, default=datetime.now)


class ArticleHistory(Base):
    __tablename__ = "article_history"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    topic = Column(String(256), nullable=False)
    source_urls = Column(String(2048), default="")
    generated_content = Column(Text)
    style_used = Column(String(128), default="")
    similarity_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.now)


class StyleModel(Base):
    __tablename__ = "style_model"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    style_name = Column(String(128), nullable=False)
    style_features = Column(Text)
    sample_sentences = Column(Text)
    source_doc_ids = Column(String(512), default="")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class OperationLog(Base):
    __tablename__ = "operation_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, default=0)
    action = Column(String(64), nullable=False)
    module = Column(String(64), nullable=False)
    detail = Column(Text)
    ip_address = Column(String(64), default="")
    created_at = Column(DateTime, default=datetime.now)
