"""文章生成接口"""
import hashlib

from fastapi import APIRouter, Depends, HTTPException
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth_utils import get_current_user
from core.conflict_check import check_similarity
from core.crawler import crawl_url
from core.llm_client import generate_article
from core.style_learn import get_style_description, get_all_styles, learn_style_from_doc
from db.models import User, ArticleHistory, ReferenceDoc, OperationLog
from db.mysql_oper import get_db
from db.redis_oper import cache_get, cache_set
from db.schemas import (
    GenerateRequest, GenerateResponse,
    CrawlRequest, CrawlResponse,
    StyleItem, ApiResponse,
)

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    req: GenerateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    logger.info(f"用户 {user.username} 请求生成文章, 主题: {req.topic}")

    # 0. 检查缓存（相同主题+风格+URL 组合命中缓存直接返回）
    cache_key = "article:" + hashlib.md5(
        f"{req.topic}:{req.style_id}:{','.join(sorted(req.source_urls))}".encode()
    ).hexdigest()
    try:
        cached = await cache_get(cache_key)
        if cached:
            logger.info(f"缓存命中: {cache_key}")
            return GenerateResponse(**cached)
    except Exception as e:
        logger.warning(f"Redis 缓存读取失败（跳过）: {e}")

    # 1. 爬取参考资料
    reference_contents = []
    for url in req.source_urls[:3]:  # 最多3个URL
        try:
            title, content = await crawl_url(url)
            # 存储参考文档
            doc = ReferenceDoc(source_url=url, title=title, content=content)
            db.add(doc)
            await db.flush()
            # 学习风格
            await learn_style_from_doc(db, doc.id)
            reference_contents.append(content)
        except ValueError as e:
            logger.warning(f"爬取失败: {url}, {e}")

    # 2. 获取风格描述
    style_desc = await get_style_description(db, req.style_id)

    # 3. 生成文章
    ref_summary = "\n---\n".join([c[:500] for c in reference_contents]) if reference_contents else ""
    content = await generate_article(req.topic, style_desc, ref_summary)

    # 4. 冲突校验
    sim_score, conflicts = check_similarity(content, reference_contents)
    if conflicts:
        logger.warning(f"检测到 {len(conflicts)} 个冲突片段，尝试重新生成")
        # 简单重试一次
        content = await generate_article(
            req.topic, style_desc, ref_summary + "\n\n注意：请避免直接引用原文，用自己的语言重新表述。"
        )
        sim_score, conflicts = check_similarity(content, reference_contents)

    # 5. 保存历史
    history = ArticleHistory(
        user_id=user.id,
        topic=req.topic,
        source_urls=",".join(req.source_urls),
        generated_content=content,
        style_used=style_desc[:128],
        similarity_score=sim_score,
    )
    db.add(history)
    db.add(OperationLog(
        user_id=user.id, action="generate", module="article",
        detail=f"生成文章: {req.topic}",
    ))
    await db.commit()

    logger.info(f"文章生成完成, id={history.id}, 相似度={sim_score:.4f}")
    # 计算风格匹配度：基于风格描述与生成内容的特征匹配
    style_match_score = _compute_style_match(content, style_desc)
    result = GenerateResponse(
        article_id=history.id,
        topic=req.topic,
        content=content,
        style_used=style_desc[:128],
        similarity_score=sim_score,
        style_match_score=style_match_score,
    )

    # 6. 写入缓存
    try:
        await cache_set(cache_key, result.model_dump(), expire=1800)
    except Exception as e:
        logger.warning(f"Redis 缓存写入失败（跳过）: {e}")

    return result


@router.post("/crawl", response_model=CrawlResponse)
async def crawl(
    req: CrawlRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    logger.info(f"用户 {user.username} 请求爬取: {req.url}")
    title, content = await crawl_url(req.url)

    doc = ReferenceDoc(source_url=req.url, title=title, content=content, category=req.category)
    db.add(doc)
    db.add(OperationLog(user_id=user.id, action="crawl", module="article", detail=f"爬取: {req.url}"))
    await db.commit()

    # 异步学习风格
    await learn_style_from_doc(db, doc.id)

    return CrawlResponse(
        doc_id=doc.id,
        title=title,
        content_preview=content[:200] + "..." if len(content) > 200 else content,
        status="success",
    )


@router.get("/styles", response_model=list[StyleItem])
async def list_styles(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    styles = await get_all_styles(db)
    return [
        StyleItem(
            id=s.id,
            style_name=s.style_name,
            style_features=s.style_features,
            sample_sentences=s.sample_sentences,
        )
        for s in styles
    ]

def _compute_style_match(content: str, style_desc: str) -> float:
    """计算风格匹配度

    采用多维度加权评分：
    1. 佛学术语覆盖率（TF 命中）：衡量内容的佛学专业程度
    2. 风格特征词与内容的语义关联：衡量风格描述与实际内容的吻合度
    3. 结构完整性：衡量文章是否具备完整的佛学文章结构

    不做硬性区间截断，分数真实反映内容质量。
    """
    if not content:
        return 0.0
    if not style_desc:
        style_desc = ""

    # ---- 维度 1：佛学术语覆盖率（权重 40%）----
    buddhist_terms = [
        "般若", "菩提", "缘起", "空性", "慈悲", "智慧", "修行", "佛法",
        "禅", "涅槃", "法门", "经典", "觉悟", "解脱", "正念", "功德",
        "因果", "业力", "菩萨", "如来", "心经", "金刚经", "中道", "无常",
    ]
    term_hits = sum(1 for t in buddhist_terms if t in content)
    term_ratio = term_hits / len(buddhist_terms)

    # ---- 维度 2：风格特征吻合度（权重 35%）----
    # 从 style_desc 中提取关键特征词，检查在 content 中的体现
    style_keywords_map = {
        "庄重": ["正如", "所云", "阐释", "论述", "综上所述"],
        "典雅": ["之", "乃", "亦", "故", "云"],
        "通俗": ["我们", "大家", "其实", "简单来说", "比如"],
        "亲和": ["朋友", "一起", "分享", "感受", "体会"],
        "简约": ["即", "便是", "无非", "不过"],
        "禅意": ["禅", "悟", "静", "空", "寂"],
        "学术": ["研究", "理论", "体系", "概念", "分析"],
        "文言": ["曰", "云", "乎", "矣", "焉", "也"],
    }
    style_score = 0.0
    matched_styles = 0
    for style_key, indicators in style_keywords_map.items():
        if style_key in style_desc:
            matched_styles += 1
            hits = sum(1 for ind in indicators if ind in content)
            style_score += hits / len(indicators)
    if matched_styles > 0:
        style_score /= matched_styles
    else:
        # 无明确风格描述时，用通用佛学文体指标
        formal_indicators = ["正如", "所云", "阐释", "综上所述", "之", "云"]
        hits = sum(1 for ind in formal_indicators if ind in content)
        style_score = hits / len(formal_indicators)

    # ---- 维度 3：结构完整性（权重 25%）----
    structure_markers = ["引言", "正文", "结语", "##", "###"]
    struct_hits = sum(1 for m in structure_markers if m in content)
    struct_ratio = min(struct_hits / len(structure_markers), 1.0)

    # ---- 综合加权 ----
    score = term_ratio * 0.40 + style_score * 0.35 + struct_ratio * 0.25

    return round(max(0.0, min(1.0, score)), 4)

