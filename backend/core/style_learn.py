"""风格学习模块 - 提取和管理写作风格"""
import json
from typing import Optional, List

from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.llm_client import extract_style
from db.models import ReferenceDoc, StyleModel

try:
    import jieba
    _HAS_JIEBA = True
except ImportError:
    _HAS_JIEBA = False


async def learn_style_from_doc(db: AsyncSession, doc_id: int) -> Optional[dict]:
    """从参考文档中学习风格特征，并聚合更新到匹配的 StyleModel"""
    result = await db.execute(select(ReferenceDoc).where(ReferenceDoc.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc or not doc.content:
        logger.warning(f"文档不存在或内容为空: doc_id={doc_id}")
        return None

    # 调用LLM提取风格
    style_json = await extract_style(doc.content)
    doc.style_features = style_json
    await db.commit()
    logger.info(f"风格学习完成: doc_id={doc_id}")

    try:
        features = json.loads(style_json)
    except json.JSONDecodeError:
        features = {"raw": style_json}

    # 聚合更新：将新文档特征汇聚至最匹配的 StyleModel
    await _aggregate_to_style_model(db, doc, features)

    return features


def _extract_keywords(text: str) -> set:
    """使用 jieba 分词提取关键词集合（过滤停用词和短词），jieba 不可用时退化为 bigram"""
    stop_words = {"的", "了", "是", "在", "和", "与", "或", "等", "为", "以",
                  "及", "对", "从", "到", "中", "上", "下", "不", "有", "被",
                  "将", "把", "也", "都", "而", "又", "所", "这", "那", "之"}
    if _HAS_JIEBA:
        words = jieba.cut(text)
        return {w.strip() for w in words if len(w.strip()) >= 2 and w.strip() not in stop_words}
    else:
        # 退化为字符 bigram
        return {text[i:i+2] for i in range(len(text) - 1)
                if len(text[i:i+2].strip()) == 2 and text[i:i+2] not in stop_words}


async def _aggregate_to_style_model(
    db: AsyncSession, doc: ReferenceDoc, features: dict
) -> None:
    """将 ReferenceDoc 的风格特征聚合到 StyleModel

    匹配策略：基于 jieba 分词后的关键词 Jaccard 相似度，选择与新文档特征
    最相似的 StyleModel 进行聚合，比字符级重叠更精准。
    """
    result = await db.execute(select(StyleModel))
    styles = list(result.scalars().all())
    if not styles:
        return

    # 从新特征中提取关键词
    new_text_parts = []
    for v in features.values():
        if isinstance(v, str):
            new_text_parts.append(v)
    new_keywords = _extract_keywords(" ".join(new_text_parts))

    if not new_keywords:
        # 无有效关键词时默认选第一个
        best_style = styles[0]
    else:
        # 对每个 StyleModel 计算 Jaccard 相似度
        best_style = None
        best_sim = -1.0
        for style in styles:
            style_text = (style.style_name or "") + " " + (style.style_features or "") + " " + (style.sample_sentences or "")
            style_keywords = _extract_keywords(style_text)
            if not style_keywords:
                continue
            intersection = new_keywords & style_keywords
            union = new_keywords | style_keywords
            sim = len(intersection) / len(union) if union else 0.0
            if sim > best_sim:
                best_sim = sim
                best_style = style

        if best_style is None:
            best_style = styles[0]

        logger.debug(f"风格匹配: best_style={best_style.style_name}, sim={best_sim:.4f}")

    # 更新 source_doc_ids
    existing_ids = set(filter(None, (best_style.source_doc_ids or "").split(",")))
    existing_ids.add(str(doc.id))
    best_style.source_doc_ids = ",".join(sorted(existing_ids))

    # 合并风格特征
    try:
        existing_features = json.loads(best_style.style_features) if best_style.style_features else {}
    except json.JSONDecodeError:
        existing_features = {}

    if isinstance(existing_features, dict) and isinstance(features, dict):
        for k, v in features.items():
            if k in existing_features and existing_features[k] != v:
                existing_features[k] = f"{existing_features[k]}；{v}"
            else:
                existing_features[k] = v
        best_style.style_features = json.dumps(existing_features, ensure_ascii=False)

    await db.commit()
    logger.info(f"风格模型已聚合更新: style_id={best_style.id}, name={best_style.style_name}, doc_id={doc.id}")


async def get_style_description(db: AsyncSession, style_id: Optional[int]) -> str:
    """获取风格描述文本"""
    if not style_id:
        return "庄重典雅的佛学学术风格"
    result = await db.execute(select(StyleModel).where(StyleModel.id == style_id))
    style = result.scalar_one_or_none()
    if style and style.style_features:
        return style.style_features
    return "庄重典雅的佛学学术风格"


async def get_all_styles(db: AsyncSession) -> List[StyleModel]:
    """获取所有风格模型"""
    result = await db.execute(select(StyleModel).order_by(StyleModel.updated_at.desc()))
    return list(result.scalars().all())
