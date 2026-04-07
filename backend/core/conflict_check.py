"""内容冲突校验模块 - 确保生成内容与参考资料无冲突"""
import re
from typing import List, Tuple

import jieba
from loguru import logger


def check_similarity(generated: str, references: List[str]) -> Tuple[float, List[str]]:
    """
    检查生成内容与参考资料的相似度
    返回: (最高相似度, 冲突片段列表)
    """
    if not references:
        return 0.0, []

    gen_words = set(jieba.cut(generated))
    max_sim = 0.0
    conflicts = []

    for ref in references:
        ref_words = set(jieba.cut(ref))
        if not ref_words or not gen_words:
            continue
        # Jaccard 相似度
        intersection = gen_words & ref_words
        union = gen_words | ref_words
        sim = len(intersection) / len(union) if union else 0.0
        max_sim = max(max_sim, sim)

        # 检测连续重复片段（超过20字视为抄袭）
        conflict_segs = _find_duplicate_segments(generated, ref, min_len=20)
        conflicts.extend(conflict_segs)

    logger.info(f"冲突校验完成, 最高相似度: {max_sim:.4f}, 冲突片段数: {len(conflicts)}")
    return max_sim, conflicts


def _find_duplicate_segments(text_a: str, text_b: str, min_len: int = 20) -> List[str]:
    """查找两段文本中的重复片段"""
    duplicates = []
    # 滑动窗口检测
    for i in range(len(text_a) - min_len + 1):
        segment = text_a[i:i + min_len]
        # 跳过纯标点或空白
        if len(re.sub(r'[\s\W]', '', segment)) < min_len // 2:
            continue
        if segment in text_b:
            duplicates.append(segment)
    # 去重
    return list(set(duplicates))[:5]
