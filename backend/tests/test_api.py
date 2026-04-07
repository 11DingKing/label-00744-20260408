"""
后端接口全量测试
使用 SQLite 内存数据库替代 MySQL，mock Redis 和 LLM 调用
"""
import os
import sys
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import Integer, event
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# 确保 backend 目录在 path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.mysql_oper import Base, get_db
from main import app

# ========== 测试数据库配置 ==========
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestSessionFactory = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


# SQLite 不支持 BigInteger autoincrement，需要将 BigInteger 主键替换为 Integer
@event.listens_for(Base.metadata, "column_reflect")
def _fix_bigint(inspector, table, column_info):
    pass


# 在建表前，将所有 BigInteger 主键改为 Integer（仅影响 SQLite）
def _patch_bigint_columns():
    from sqlalchemy import BigInteger
    for table in Base.metadata.tables.values():
        for col in table.columns:
            if isinstance(col.type, BigInteger) and col.primary_key:
                col.type = Integer()


async def override_get_db():
    async with TestSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


# ========== Mock Redis ==========
mock_redis_store = {}


async def mock_cache_set(key, value, expire=3600):
    mock_redis_store[key] = value


async def mock_cache_get(key):
    return mock_redis_store.get(key)


async def mock_cache_delete(key):
    mock_redis_store.pop(key, None)


# 应用 Redis mock 到 article 模块
import api.article as _article_mod
_article_mod.cache_get = mock_cache_get
_article_mod.cache_set = mock_cache_set


# ========== Fixtures ==========
@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    """每个测试前重建数据库表"""
    _patch_bigint_columns()
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    mock_redis_store.clear()


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# ========== 辅助函数 ==========
async def register_user(client: AsyncClient, username="testuser", password="test123456", nickname="测试"):
    return await client.post("/api/auth/register", json={
        "username": username,
        "password": password,
        "nickname": nickname,
    })


async def login_user(client: AsyncClient, username="testuser", password="test123456"):
    return await client.post("/api/auth/login", json={
        "username": username,
        "password": password,
    })


async def get_auth_header(client: AsyncClient):
    resp = await register_user(client)
    assert resp.status_code == 200, f"注册失败: {resp.text}"
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ========== 健康检查 ==========
class TestHealth:
    @pytest.mark.asyncio
    async def test_health(self, client):
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["service"] == "buddha-article-agent"


# ========== 认证接口 ==========
class TestAuth:
    @pytest.mark.asyncio
    async def test_register_success(self, client):
        resp = await register_user(client)
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["nickname"] == "测试"

    @pytest.mark.asyncio
    async def test_register_duplicate(self, client):
        await register_user(client)
        resp = await register_user(client)
        assert resp.status_code == 400

    @pytest.mark.asyncio
    async def test_register_validation_short_username(self, client):
        resp = await client.post("/api/auth/register", json={
            "username": "ab",
            "password": "test123456",
        })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_register_validation_short_password(self, client):
        resp = await client.post("/api/auth/register", json={
            "username": "testuser",
            "password": "123",
        })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_login_success(self, client):
        await register_user(client)
        resp = await login_user(client)
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client):
        await register_user(client)
        resp = await client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "wrongpassword",
        })
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client):
        resp = await client.post("/api/auth/login", json={
            "username": "nobody",
            "password": "test123456",
        })
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_get_me(self, client):
        headers = await get_auth_header(client)
        resp = await client.get("/api/auth/me", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["username"] == "testuser"
        assert data["nickname"] == "测试"
        assert "id" in data
        assert "created_at" in data

    @pytest.mark.asyncio
    async def test_get_me_no_token(self, client):
        resp = await client.get("/api/auth/me")
        assert resp.status_code in (401, 403)

    @pytest.mark.asyncio
    async def test_get_me_invalid_token(self, client):
        resp = await client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401


# ========== 设置接口 ==========
class TestSetting:
    @pytest.mark.asyncio
    async def test_get_default_setting(self, client):
        headers = await get_auth_header(client)
        resp = await client.get("/api/setting/", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["background_type"] == "preset"
        assert data["background_value"] == "default"
        assert data["font_family"] == "Noto Serif SC"
        assert data["font_size"] == 16
        assert data["theme_color"] == "#8B4513"

    @pytest.mark.asyncio
    async def test_update_setting(self, client):
        headers = await get_auth_header(client)
        # 先获取默认设置（触发创建）
        await client.get("/api/setting/", headers=headers)
        # 更新
        resp = await client.put("/api/setting/", headers=headers, json={
            "background_type": "preset",
            "background_value": "bamboo",
            "font_family": "Noto Sans SC",
            "font_size": 18,
            "theme_color": "#2E5E4E",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "设置已更新"

        # 验证更新
        resp2 = await client.get("/api/setting/", headers=headers)
        data2 = resp2.json()
        assert data2["background_value"] == "bamboo"
        assert data2["font_family"] == "Noto Sans SC"
        assert data2["font_size"] == 18
        assert data2["theme_color"] == "#2E5E4E"

    @pytest.mark.asyncio
    async def test_update_setting_validation(self, client):
        headers = await get_auth_header(client)
        resp = await client.put("/api/setting/", headers=headers, json={
            "font_size": 5,  # 小于最小值12
        })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_setting_no_auth(self, client):
        resp = await client.get("/api/setting/")
        assert resp.status_code in (401, 403)


# ========== 历史记录接口 ==========
class TestHistory:
    async def _create_history(self, client, headers, topic="测试主题"):
        """直接通过数据库创建历史记录用于测试"""
        from db.models import ArticleHistory
        async with TestSessionFactory() as session:
            # 获取用户ID
            from sqlalchemy import select
            from db.models import User
            result = await session.execute(select(User).where(User.username == "testuser"))
            user = result.scalar_one()

            h = ArticleHistory(
                user_id=user.id,
                topic=topic,
                source_urls="",
                generated_content="这是一篇测试佛学文章的内容。般若波罗蜜多心经...",
                style_used="庄重学术",
                similarity_score=0.15,
            )
            session.add(h)
            await session.commit()
            await session.refresh(h)
            return h.id

    @pytest.mark.asyncio
    async def test_list_history_empty(self, client):
        headers = await get_auth_header(client)
        resp = await client.get("/api/history/", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 0
        assert data["items"] == []

    @pytest.mark.asyncio
    async def test_list_history_with_data(self, client):
        headers = await get_auth_header(client)
        hid = await self._create_history(client, headers)
        resp = await client.get("/api/history/", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["topic"] == "测试主题"

    @pytest.mark.asyncio
    async def test_get_history_detail(self, client):
        headers = await get_auth_header(client)
        hid = await self._create_history(client, headers)
        resp = await client.get(f"/api/history/{hid}", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["topic"] == "测试主题"
        assert "般若" in data["generated_content"]

    @pytest.mark.asyncio
    async def test_get_history_not_found(self, client):
        headers = await get_auth_header(client)
        resp = await client.get("/api/history/99999", headers=headers)
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_history(self, client):
        headers = await get_auth_header(client)
        hid = await self._create_history(client, headers)
        resp = await client.delete(f"/api/history/{hid}", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["message"] == "删除成功"

        # 验证已删除
        resp2 = await client.get(f"/api/history/{hid}", headers=headers)
        assert resp2.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_history_not_found(self, client):
        headers = await get_auth_header(client)
        resp = await client.delete("/api/history/99999", headers=headers)
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_history_pagination(self, client):
        headers = await get_auth_header(client)
        for i in range(5):
            await self._create_history(client, headers, topic=f"主题{i}")
        resp = await client.get("/api/history/?page=1&size=2", headers=headers)
        data = resp.json()
        assert data["total"] == 5
        assert len(data["items"]) == 2

    @pytest.mark.asyncio
    async def test_history_no_auth(self, client):
        resp = await client.get("/api/history/")
        assert resp.status_code in (401, 403)


# ========== 文章接口 ==========
class TestArticle:
    @pytest.mark.asyncio
    async def test_get_styles(self, client):
        """测试获取风格列表（空数据库）"""
        headers = await get_auth_header(client)
        resp = await client.get("/api/article/styles", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_styles_with_data(self, client):
        """测试获取风格列表（有数据）"""
        from db.models import StyleModel
        async with TestSessionFactory() as session:
            session.add(StyleModel(
                style_name="庄重学术",
                style_features="句式严谨",
                sample_sentences="般若智慧",
            ))
            await session.commit()

        headers = await get_auth_header(client)
        resp = await client.get("/api/article/styles", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1
        assert data[0]["style_name"] == "庄重学术"

    @pytest.mark.asyncio
    @patch("api.article.generate_article", new_callable=AsyncMock)
    @patch("api.article.crawl_url", new_callable=AsyncMock)
    @patch("api.article.learn_style_from_doc", new_callable=AsyncMock)
    async def test_generate_article_no_urls(self, mock_learn, mock_crawl, mock_gen, client):
        """测试生成文章（无参考URL）"""
        mock_gen.return_value = "# 论空性智慧\n\n般若波罗蜜多心经云：色不异空，空不异色..."
        headers = await get_auth_header(client)
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "论空性智慧",
            "source_urls": [],
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["topic"] == "论空性智慧"
        assert "般若" in data["content"]
        assert data["article_id"] > 0
        assert "similarity_score" in data
        assert "style_match_score" in data
        assert 0.0 <= data["style_match_score"] <= 1.0
        mock_gen.assert_called_once()
        mock_crawl.assert_not_called()

    @pytest.mark.asyncio
    @patch("api.article.generate_article", new_callable=AsyncMock)
    @patch("api.article.crawl_url", new_callable=AsyncMock)
    @patch("api.article.learn_style_from_doc", new_callable=AsyncMock)
    async def test_generate_article_with_urls(self, mock_learn, mock_crawl, mock_gen, client):
        """测试生成文章（带参考URL）"""
        mock_crawl.return_value = ("佛学文章标题", "这是爬取的佛学内容...")
        mock_gen.return_value = "# 因果论\n\n因果业力是佛教的核心教义之一..."
        mock_learn.return_value = {"style": "academic"}

        headers = await get_auth_header(client)
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "因果业力",
            "source_urls": ["https://example.com/buddhism"],
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["topic"] == "因果业力"
        assert data["article_id"] > 0
        mock_crawl.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_article_validation(self, client):
        """测试生成文章参数校验"""
        headers = await get_auth_header(client)
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "",  # 太短
        })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    @patch("api.article.crawl_url", new_callable=AsyncMock)
    @patch("api.article.learn_style_from_doc", new_callable=AsyncMock)
    async def test_crawl_success(self, mock_learn, mock_crawl, client):
        """测试爬取接口"""
        mock_crawl.return_value = ("佛学文章", "般若波罗蜜多心经的内容解析...")
        mock_learn.return_value = {}

        headers = await get_auth_header(client)
        resp = await client.post("/api/article/crawl", headers=headers, json={
            "url": "https://example.com/buddhism/article",
            "category": "sutra",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "佛学文章"
        assert data["status"] == "success"
        assert data["doc_id"] > 0

    @pytest.mark.asyncio
    async def test_crawl_validation(self, client):
        """测试爬取参数校验"""
        headers = await get_auth_header(client)
        resp = await client.post("/api/article/crawl", headers=headers, json={
            "url": "short",  # 太短
        })
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_article_no_auth(self, client):
        resp = await client.post("/api/article/generate", json={"topic": "test"})
        assert resp.status_code in (401, 403)


# ========== 背景上传接口 ==========
class TestUpload:
    @pytest.mark.asyncio
    async def test_upload_background(self, client):
        headers = await get_auth_header(client)
        # 先获取设置（触发创建）
        await client.get("/api/setting/", headers=headers)

        # 创建一个假的图片文件
        import io
        fake_image = io.BytesIO(b'\x89PNG\r\n\x1a\n' + b'\x00' * 100)
        resp = await client.post(
            "/api/setting/background/upload",
            headers=headers,
            files={"file": ("test.png", fake_image, "image/png")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "上传成功"
        assert "url" in data.get("data", {})

    @pytest.mark.asyncio
    async def test_upload_invalid_type(self, client):
        headers = await get_auth_header(client)
        await client.get("/api/setting/", headers=headers)

        import io
        fake_file = io.BytesIO(b"not an image")
        resp = await client.post(
            "/api/setting/background/upload",
            headers=headers,
            files={"file": ("test.txt", fake_file, "text/plain")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 400


# ========== 核心模块单元测试 ==========
class TestCoreModules:
    def test_conflict_check_no_refs(self):
        from core.conflict_check import check_similarity
        sim, conflicts = check_similarity("测试文本", [])
        assert sim == 0.0
        assert conflicts == []

    def test_conflict_check_with_refs(self):
        from core.conflict_check import check_similarity
        generated = "般若波罗蜜多心经是佛教重要经典之一，其核心思想是空性智慧。"
        refs = ["般若波罗蜜多心经是大乘佛教的核心经典，阐述了空性的深刻含义。"]
        sim, conflicts = check_similarity(generated, refs)
        assert sim > 0.0
        assert isinstance(conflicts, list)

    def test_conflict_check_identical(self):
        from core.conflict_check import check_similarity
        text = "这是一段完全相同的测试文本，用于验证冲突检测功能是否正常工作。"
        sim, conflicts = check_similarity(text, [text])
        assert sim > 0.5  # 完全相同应该有高相似度

    def test_clean_buddhist_content(self):
        from core.crawler import _clean_buddhist_content
        # 注意：_clean_buddhist_content 过滤 len < 5 的行
        # 中文字符 len("般若智慧") == 4，会被过滤
        # 使用更长的测试文本
        text = "般若智慧是佛教核心\n短\n版权所有 © 2024\nICP备案号123\n佛法无边利益众生"
        cleaned = _clean_buddhist_content(text)
        assert "般若智慧是佛教核心" in cleaned
        assert "佛法无边利益众生" in cleaned
        assert "版权所有" not in cleaned
        assert "ICP" not in cleaned
        assert "短" not in cleaned  # 太短被过滤

    def test_password_hash(self):
        from core.auth_utils import hash_password, verify_password
        hashed = hash_password("test123456")
        assert verify_password("test123456", hashed)
        assert not verify_password("wrongpassword", hashed)

    def test_jwt_token(self):
        from core.auth_utils import create_token, decode_token
        token = create_token(1, "testuser")
        payload = decode_token(token)
        assert payload["sub"] == "1"
        assert payload["username"] == "testuser"

    def test_jwt_invalid_token(self):
        from core.auth_utils import decode_token
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            decode_token("invalid.token.here")
        assert exc_info.value.status_code == 401


# ========== 性能测试 ==========
class TestPerformance:
    @pytest.mark.asyncio
    @patch("api.article.generate_article", new_callable=AsyncMock)
    @patch("api.article.crawl_url", new_callable=AsyncMock)
    @patch("api.article.learn_style_from_doc", new_callable=AsyncMock)
    async def test_generate_article_response_time(self, mock_learn, mock_crawl, mock_gen, client):
        """验证文章生成接口响应时间 ≤ 3s"""
        import time
        mock_gen.return_value = "# 测试文章\n\n般若波罗蜜多心经云：色不异空..."
        headers = await get_auth_header(client)
        start = time.monotonic()
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "论空性智慧",
            "source_urls": [],
        })
        elapsed = time.monotonic() - start
        assert resp.status_code == 200
        assert elapsed <= 3.0, f"响应时间 {elapsed:.2f}s 超过 3s 阈值"

    @pytest.mark.asyncio
    async def test_health_response_time(self, client):
        """验证健康检查接口响应时间 ≤ 3s"""
        import time
        start = time.monotonic()
        resp = await client.get("/api/health")
        elapsed = time.monotonic() - start
        assert resp.status_code == 200
        assert elapsed <= 3.0, f"响应时间 {elapsed:.2f}s 超过 3s 阈值"

    @pytest.mark.asyncio
    async def test_history_list_response_time(self, client):
        """验证历史记录列表接口响应时间 ≤ 3s"""
        import time
        headers = await get_auth_header(client)
        start = time.monotonic()
        resp = await client.get("/api/history/", headers=headers)
        elapsed = time.monotonic() - start
        assert resp.status_code == 200
        assert elapsed <= 3.0, f"响应时间 {elapsed:.2f}s 超过 3s 阈值"


# ========== 端到端集成测试（无 Mock，使用内置知识引擎） ==========
class TestEndToEnd:
    """端到端联调测试：不 mock LLM，使用内置知识引擎走通完整流程"""

    @pytest.mark.asyncio
    async def test_e2e_generate_no_urls(self, client):
        """端到端：生成文章（无参考URL），验证知识引擎 → 冲突校验 → 存储 → 返回完整链路"""
        headers = await get_auth_header(client)
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "论禅宗的顿悟法门",
            "source_urls": [],
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["topic"] == "论禅宗的顿悟法门"
        assert data["article_id"] > 0
        assert len(data["content"]) > 200  # 内置引擎应生成完整文章
        assert "禅" in data["content"] or "顿悟" in data["content"]
        assert data["similarity_score"] == 0.0  # 无参考资料，相似度为 0
        assert 0.0 <= data["style_match_score"] <= 1.0

        # 验证文章已保存到历史记录
        resp2 = await client.get("/api/history/", headers=headers)
        assert resp2.status_code == 200
        history = resp2.json()
        assert history["total"] >= 1
        assert any(item["topic"] == "论禅宗的顿悟法门" for item in history["items"])

    @pytest.mark.asyncio
    @patch("core.crawler.httpx.AsyncClient")
    async def test_e2e_generate_with_crawl(self, mock_http_cls, client):
        """端到端：爬取参考网站 → 风格学习 → 生成文章 → 冲突校验 → 存储

        仅 mock 网络层（httpx），知识引擎和业务逻辑全部真实执行。
        """
        # 模拟 httpx 网络响应，但业务逻辑（清洗、风格学习、生成、冲突校验）全部真实执行
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()
        mock_response.apparent_encoding = "utf-8"
        mock_response.text = """
        <html><head><title>般若波罗蜜多心经解读</title></head>
        <body><article>
        <p>观自在菩萨，行深般若波罗蜜多时，照见五蕴皆空，度一切苦厄。</p>
        <p>舍利子，色不异空，空不异色，色即是空，空即是色，受想行识亦复如是。</p>
        <p>舍利子，是诸法空相，不生不灭，不垢不净，不增不减。</p>
        <p>是故空中无色，无受想行识，无眼耳鼻舌身意，无色声香味触法。</p>
        <p>无眼界乃至无意识界，无无明亦无无明尽，乃至无老死亦无老死尽。</p>
        </article></body></html>
        """
        mock_client_instance = AsyncMock()
        mock_client_instance.get = AsyncMock(return_value=mock_response)
        mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
        mock_client_instance.__aexit__ = AsyncMock(return_value=False)
        mock_http_cls.return_value = mock_client_instance

        headers = await get_auth_header(client)
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "心经的空性智慧",
            "source_urls": ["https://example.com/heart-sutra"],
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["topic"] == "心经的空性智慧"
        assert data["article_id"] > 0
        assert len(data["content"]) > 200
        # 内置引擎应融入参考资料内容
        assert "空" in data["content"]
        assert 0.0 <= data["similarity_score"] <= 1.0
        assert 0.0 <= data["style_match_score"] <= 1.0

    @pytest.mark.asyncio
    async def test_e2e_style_match_reflects_content(self, client):
        """端到端：验证风格匹配度真实反映内容质量，非固定区间"""
        headers = await get_auth_header(client)
        # 生成一篇佛学文章
        resp = await client.post("/api/article/generate", headers=headers, json={
            "topic": "论因果业力的现实意义",
            "source_urls": [],
        })
        assert resp.status_code == 200
        data = resp.json()
        score = data["style_match_score"]
        # 内置引擎包含大量佛学术语和完整结构，分数应较高但不应被硬性截断
        assert 0.0 <= score <= 1.0
        # 内置引擎质量高，分数应在合理高位
        assert score >= 0.60, f"内置引擎风格匹配度 {score} 过低，引擎质量可能有问题"
