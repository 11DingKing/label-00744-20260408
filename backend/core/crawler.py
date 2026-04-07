"""网站爬取模块 - 佛学内容抓取与清洗"""
import re
from typing import Optional, Tuple

import httpx
from bs4 import BeautifulSoup
from loguru import logger

# 佛学内容清洗：移除广告、导航等无关内容
NOISE_TAGS = ["script", "style", "nav", "footer", "header", "aside", "iframe", "form"]
NOISE_CLASSES = ["ad", "advertisement", "sidebar", "comment", "share", "related"]

# 反爬请求头
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


async def crawl_url(url: str) -> Tuple[str, str]:
    """爬取指定URL的佛学内容，返回 (title, cleaned_content)"""
    logger.info(f"开始爬取: {url}")
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            resp = await client.get(url, headers=HEADERS)
            resp.raise_for_status()
            # httpx 自动根据响应头检测编码，若未指定则默认 utf-8
            if resp.encoding is None or resp.encoding == "ascii":
                resp.encoding = "utf-8"
            html = resp.text
    except httpx.HTTPError as e:
        logger.error(f"爬取失败: {url}, 错误: {e}")
        raise ValueError(f"无法访问目标网站: {e}")

    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else "未知标题"

    # 移除噪声标签
    for tag in NOISE_TAGS:
        for el in soup.find_all(tag):
            el.decompose()

    # 移除噪声class
    for cls in NOISE_CLASSES:
        for el in soup.find_all(class_=re.compile(cls, re.I)):
            el.decompose()

    # 提取正文
    article = soup.find("article") or soup.find("div", class_=re.compile("content|article|post|body", re.I))
    if article:
        text = article.get_text(separator="\n", strip=True)
    else:
        text = soup.body.get_text(separator="\n", strip=True) if soup.body else ""

    cleaned = _clean_buddhist_content(text)
    logger.info(f"爬取完成: {title}, 内容长度: {len(cleaned)}")
    return title, cleaned


def _clean_buddhist_content(text: str) -> str:
    """佛学内容清洗：去除无关内容，保留佛学相关段落"""
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if len(line) < 5:
            continue
        # 过滤明显的非内容行
        if any(kw in line for kw in ["版权所有", "Copyright", "备案号", "ICP", "点击量", "阅读量"]):
            continue
        cleaned_lines.append(line)
    return "\n".join(cleaned_lines)
