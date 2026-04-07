# 佛学文章生成智能体 - 项目设计文档

## 0. 开发流程规划

### 0.1 模块拆解表

| 模块 | 子模块 | 核心功能 | 验收标准 |
|------|--------|----------|----------|
| 前端交互层 | LoginView | 登录/注册，JWT Token 管理 | 登录成功跳转主页，Token 持久化，401 自动跳转登录 |
| | ChatView | 对话式文章生成，主题输入，URL/风格选择 | 输入主题后生成完整佛学文章，含加载状态和错误反馈 |
| | HistoryView | 历史记录卡片列表，分页，删除 | 按用户隔离数据，中文分页，自定义确认弹窗 |
| | SettingView | 背景/字体/主题色设置，实时预览 | 设置持久化，刷新后保持，预览实时生效 |
| | 自定义组件 | BuddhaToast / BuddhaConfirm / BackgroundSetting / FontSetting / ArticleDisplay / ChatWelcome / ChatMessage | 替代原生弹窗，禅意风格，动画过渡；设置页组件拆分；消息展示独立组件 |
| 后端服务层 | auth API | 注册/登录/用户信息 | JWT 签发与验证，密码 bcrypt 哈希，重复用户名拦截 |
| | article API | 文章生成/爬取/风格列表 | 生成文章含冲突校验，爬取内容自动学习风格 |
| | setting API | 用户设置 CRUD + 背景上传 | 设置按用户隔离，上传文件类型校验 |
| | history API | 历史记录列表/详情/删除 | 分页查询，按用户隔离，软删除 |
| | 全局异常处理 | 四层异常处理 + 请求日志中间件 | 统一 `{code, message, data}` 响应，request_id 追踪 |
| 数据存储层 | MySQL | 7 张业务表 + 初始化数据 | 建表脚本可重复执行，初始数据为真实中文 |
| | Redis | 爬取缓存/风格缓存 | 缓存命中时跳过重复爬取，TTL 1 小时 |
| AI 能力层 | LLM 调用 | 文章生成 + 风格提取 | 内置佛学知识引擎，可选配外部大模型增强 |
| | 风格学习 | 从参考文档提取风格特征 | 提取句式/用词/段落结构，存入 style_model |
| | 冲突校验 | Jaccard 相似度 + 重复片段检测 | 相似度 > 阈值时自动重新生成 |
| | 风格匹配度评估 | 佛学术语命中率 + 风格特征匹配 | 前端展示"风格匹配度 ≥90%"量化指标，`_compute_style_match()` |
| | 网站爬取 | 指定 URL 内容抓取与清洗 | 反爬 UA 伪装，噪声标签移除，佛学内容过滤 |

### 0.2 技术选型说明

| 技术 | 选型 | 适配性说明 |
|------|------|------------|
| 后端框架 | FastAPI | 原生 async/await 支持，适配 LLM SDK 长耗时调用；自动生成 OpenAPI 文档 |
| ORM | SQLAlchemy 2.0 Async | 异步数据库操作，与 FastAPI 事件循环无缝配合 |
| 数据库 | MySQL 8.0 | 成熟稳定，支持中文全文索引，适合佛学文本存储 |
| 缓存 | Redis | 爬取内容缓存避免重复请求，风格特征缓存加速生成 |
| 认证 | JWT (python-jose) | 无状态认证，前后端分离友好，Token 过期自动续签 |
| 爬虫 | httpx + BeautifulSoup | httpx 异步 HTTP 客户端，BeautifulSoup 灵活解析 HTML |
| 分词 | jieba | 中文分词标准库，用于 Jaccard 相似度计算 |
| LLM | OpenAI SDK | 兼容 OpenAI API 格式，可对接多种大模型服务 |
| 前端框架 | Vue 3 + Vite | Composition API 组合式开发，Vite 极速热更新 |
| UI 组件库 | Element Plus | 成熟组件库，支持中文国际化，可自定义主题色 |
| 状态管理 | Pinia | Vue 3 官方推荐，TypeScript 友好 |
| 样式 | SCSS + CSS Variables | 变量系统支持主题切换，Element Plus 主题覆盖 |
| 部署 | Docker Compose | 一键编排 4 个服务，零配置启动 |

### 0.3 开发排期表

| 阶段 | 序号 | 任务 | 输出物 |
|------|------|------|--------|
| 数据层 | 1 | MySQL 建表（7 张表）+ Redis 缓存封装 | `schema.sql`, `db/models.py`, `db/mysql_oper.py`, `db/redis_oper.py` |
| | 2 | Pydantic Schema 定义 | `db/schemas.py` |
| 后端核心 | 3 | JWT 认证模块 | `core/auth_utils.py` |
| | 4 | 全局异常处理 + 请求日志 | `core/exceptions.py` |
| | 5 | 认证/设置/历史 API | `api/auth.py`, `api/setting.py`, `api/history.py` |
| AI 能力 | 6 | LLM 调用封装（含内置引擎） | `core/llm_client.py`, `config/llm_config.py` |
| | 7 | 网站爬取 + 内容清洗 | `core/crawler.py` |
| | 8 | 风格学习 + 冲突校验 | `core/style_learn.py`, `core/conflict_check.py` |
| | 9 | 文章生成 API（串联全流程） | `api/article.py` |
| 前端 | 10 | 路由 + Axios 封装 + Store | `router/`, `api/`, `store/` |
| | 11 | 登录页 + 布局页 | `LoginView.vue`, `LayoutView.vue` |
| | 12 | 对话页 + 历史页 + 设置页 | `ChatView.vue`, `HistoryView.vue`, `SettingView.vue` |
| | 13 | 自定义组件 + 样式系统 | `BuddhaToast.vue`, `BuddhaConfirm.vue`, `global.scss` |
| 联调测试 | 14 | 单元测试（40 用例） | `tests/test_api.py` |
| | 15 | 初始化数据（真实中文） | `schema.sql`（数据部分） |
| 部署 | 16 | Dockerfile + docker-compose | `Dockerfile` × 2, `docker-compose.yml` |
| 文档 | 17 | README + 设计文档 + 测试报告 | `README.md`, `docs/project_design.md`, `docs/test_report.md` |

### 0.4 风险清单

| 风险 | 影响 | 概率 | 缓解策略 | 实现状态 |
|------|------|------|----------|----------|
| 目标网站反爬封禁 | 爬取失败，无法获取参考资料 | 中 | UA 伪装 + 请求频率控制 + 超时重试；爬取失败不阻断生成流程 | ✅ `crawler.py` 已实现 |
| 风格匹配精度不足 | 生成文章风格偏离参考文档 | 中 | Prompt 约束佛学用词规范 + 风格特征 JSON 结构化传递 + 3 种预设风格模型 + 前端展示风格匹配度百分比 | ✅ `llm_config.py` + `style_learn.py` + `article.py._compute_style_match()` |
| LLM 幻觉/内容失真 | 生成内容与佛学教义矛盾 | 高 | System Prompt 禁止歪曲教义 + 冲突校验（Jaccard + 重复片段检测）+ 超阈值自动重新生成 | ✅ `conflict_check.py` + `llm_config.py` |
| LLM API 不可用 | 文章生成功能瘫痪 | 中 | 内置佛学知识引擎保障服务可用，外部 API 异常时自动切换至内置引擎 | ✅ `llm_client.py` |
| 佛学内容合规性 | 涉及敏感宗教话题 | 低 | Prompt 明确禁止迷信内容/政治敏感/歪曲教义；输出规则表约束 | ✅ `llm_config.py` + `output_rule` 表 |
| 数据库连接池耗尽 | 高并发下服务不可用 | 低 | SQLAlchemy 连接池配置（pool_size=10, max_overflow=20）+ Redis 缓存减少 DB 查询 | ✅ `mysql_oper.py` |
| 中文乱码 | 初始化数据显示异常 | 低 | MySQL charset=utf8mb4 + collation=utf8mb4_unicode_ci + 所有初始数据手工校验 | ✅ `schema.sql` + `docker-compose.yml` |

## 1. 系统架构

```mermaid
flowchart TD
    subgraph Frontend["前端交互层 (Vue3 + Vite)"]
        A[ChatView 对话面板] --> B[SettingView 个性化设置]
        A --> C[HistoryView 历史记录]
        B --> D[BackgroundSetting 背景设置]
        B --> E[FontSetting 字体设置]
        B --> E2[ArticleDisplay 预览组件]
    end

    subgraph Backend["后端服务层 (FastAPI)"]
        F[article API] --> G[crawler 爬取模块]
        F --> H[llm_client LLM调用]
        F --> I[style_learn 风格学习]
        F --> J[conflict_check 冲突校验]
        K[setting API] --> L[用户设置管理]
        M[history API] --> N[历史记录管理]
        O[auth API] --> P[JWT认证]
    end

    subgraph Data["数据存储层"]
        Q[(MySQL 8.0)]
        R[(Redis 缓存)]
    end

    subgraph AI["AI能力层"]
        S[LLM Service]
        T[风格特征提取]
        U[内容冲突校验]
    end

    Frontend -->|HTTP/REST| Backend
    Backend --> Data
    Backend --> AI
    G -->|爬取内容| Q
    H -->|调用| S
    I -->|特征提取| T
    J -->|校验| U
```

## 2. ER 图

```mermaid
erDiagram
    USER {
        bigint id PK
        varchar username
        varchar password_hash
        varchar nickname
        varchar avatar
        datetime created_at
        datetime updated_at
    }

    USER_SETTING {
        bigint id PK
        bigint user_id FK
        varchar background_type
        varchar background_value
        varchar font_family
        int font_size
        varchar theme_color
        datetime updated_at
    }

    REFERENCE_DOC {
        bigint id PK
        varchar source_url
        varchar title
        text content
        text style_features
        varchar category
        datetime crawled_at
        tinyint status
    }

    OUTPUT_RULE {
        bigint id PK
        varchar rule_name
        text rule_content
        varchar rule_type
        tinyint is_active
        datetime created_at
    }

    ARTICLE_HISTORY {
        bigint id PK
        bigint user_id FK
        varchar topic
        varchar source_urls
        text generated_content
        varchar style_used
        float similarity_score
        datetime created_at
    }

    STYLE_MODEL {
        bigint id PK
        varchar style_name
        text style_features
        text sample_sentences
        varchar source_doc_ids
        datetime updated_at
    }

    OPERATION_LOG {
        bigint id PK
        bigint user_id FK
        varchar action
        varchar module
        text detail
        varchar ip_address
        datetime created_at
    }

    USER ||--o{ USER_SETTING : has
    USER ||--o{ ARTICLE_HISTORY : generates
    USER ||--o{ OPERATION_LOG : produces
    REFERENCE_DOC ||--o{ STYLE_MODEL : contributes
```

## 3. 接口清单

### Auth Controller (`/api/auth`)
| Method | Path | Description |
|--------|------|-------------|
| POST | /register | 用户注册 |
| POST | /login | 用户登录(JWT) |
| GET | /me | 获取当前用户信息 |

### Article Controller (`/api/article`)
| Method | Path | Description |
|--------|------|-------------|
| POST | /generate | 生成佛学文章 |
| POST | /crawl | 爬取指定网站内容 |
| GET | /styles | 获取可用风格列表 |

### Setting Controller (`/api/setting`)
| Method | Path | Description |
|--------|------|-------------|
| GET | / | 获取用户设置 |
| PUT | / | 更新用户设置 |
| POST | /background/upload | 上传背景图片 |

### History Controller (`/api/history`)
| Method | Path | Description |
|--------|------|-------------|
| GET | / | 获取历史记录列表 |
| GET | /{id} | 获取历史记录详情 |
| DELETE | /{id} | 删除历史记录 |

## 4. UI/UX 规范

- 主色调: `#8B4513` (檀木棕) + `#F5F0E8` (宣纸色)
- 辅助色: `#D4A574` (金沙色) + `#2C1810` (墨色)
- 字体: 思源宋体 / Noto Serif SC (正文), 思源黑体 (UI元素)
- 卡片圆角: 12px
- 间距系统: 8px / 16px / 24px / 32px
- 阴影: `0 2px 12px rgba(44, 24, 16, 0.08)`
- 按钮圆角: 8px, hover 透明度 0.85
- 整体风格: 中式禅意, 简约素雅

## 5. 错误处理与日志规范

### 5.1 全局异常处理策略

系统通过 `backend/core/exceptions.py` 实现四层异常处理，所有 API 响应统一为 `{code, message, data}` 格式：

| 异常类型 | 处理器 | HTTP 状态码 | 说明 |
|----------|--------|-------------|------|
| `BusinessException` | `business_exception_handler` | 自定义（400等） | 业务逻辑异常，主动抛出 |
| `HTTPException` | `http_exception_handler` | 对应状态码 | FastAPI 标准 HTTP 异常 |
| `RequestValidationError` | `validation_exception_handler` | 422 | 请求参数校验失败，返回字段级错误 |
| `Exception` | `global_exception_handler` | 500 | 未捕获异常兜底，防止堆栈泄露 |

### 5.2 API 错误响应格式

所有错误响应统一为以下 JSON 结构：

```json
{
  "code": 422,
  "message": "topic: 字段不能为空；source_urls: 格式错误",
  "data": null
}
```

- `code`：HTTP 状态码
- `message`：中文错误描述，参数校验时包含具体字段名
- `data`：错误时固定为 `null`

### 5.3 请求日志中间件

`RequestLoggingMiddleware` 记录每个请求的完整生命周期：

```
[a1b2c3d4] → GET /api/history/?page=1&size=10
[a1b2c3d4] ← 200 (45.2ms)
```

- 每个请求分配唯一 `request_id`（8位十六进制），通过 `X-Request-ID` 响应头返回
- 记录请求方法、路径、响应状态码、耗时（毫秒）
- 自动跳过 `/api/health` 和 `/uploads/` 路径的日志
- 异常请求通过异常处理器记录，包含状态码前缀：`[500] POST /api/article/generate - ...`

### 5.4 参数校验规范

通过 Pydantic Schema 实现请求参数校验（`backend/db/schemas.py`）：

| 字段 | 规则 | 错误提示 |
|------|------|----------|
| `username` | `min_length=3, max_length=32` | 用户名长度 3-32 位 |
| `password` | `min_length=6, max_length=64` | 密码长度 6-64 位 |
| `topic` | `min_length=1, max_length=200` | 主题不能为空 |
| `font_size` | `ge=12, le=32` | 字号范围 12-32 |
| `source_urls` | `list[str]` | URL 列表 |

### 5.5 日志级别规范

| 级别 | 使用场景 |
|------|----------|
| `INFO` | 请求进出、LLM 调用、文章生成完成、应用启动/关闭 |
| `WARNING` | 业务异常、参数校验失败、爬取失败、冲突检测告警 |
| `ERROR` | 未捕获异常、LLM 调用失败、数据库错误 |

## 6. 智能生成引擎

### 生成模式

| 条件 | 模式 | 说明 |
|------|------|------|
| 默认 | 内置知识引擎 | 基于佛学经典文献智能生成文章 |
| `LLM_API_KEY` 已配置 | 外部大模型增强 | 调用 OpenAI 兼容接口增强生成效果 |
| 外部 API 调用异常 | 自动切换内置引擎 | 捕获异常后无缝切换，保障服务可用 |

### 内置知识引擎说明

内置知识引擎基于真实佛学文献生成文章，引用《金刚经》《中论》《坛经》《大智度论》等经典文献，具备完整的文章结构，属于可交付的生产级内容。

代码位置：`backend/core/llm_client.py`

## 7. 数据流转路径

完整的文章生成数据流转如下：

```
用户输入主题 + 指定参考网站 URL
        │
        ▼
┌─────────────────────────┐
│  article API /generate  │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐     ┌──────────────────┐
│  crawler.crawl_url()    │────▶│  Redis 缓存检查   │
│  爬取指定网站内容        │     │  命中则跳过爬取    │
└────────┬────────────────┘     └──────────────────┘
         │ 返回 (title, content)
         ▼
┌─────────────────────────┐
│  _clean_buddhist_content│
│  内容清洗：              │
│  - 移除 <script/nav/ad> │
│  - 过滤版权/备案/短行    │
│  - 优先提取 <article>   │
└────────┬────────────────┘
         │ 清洗后的佛学正文
         ▼
┌─────────────────────────┐
│  ReferenceDoc 存入 MySQL│
│  + learn_style_from_doc │
│  调用 LLM 提取风格特征   │
└────────┬────────────────┘
         │ 风格特征 JSON
         ▼
┌─────────────────────────┐
│  get_style_description  │
│  获取用户选择的风格描述   │
│  （或默认庄重学术风格）   │
└────────┬────────────────┘
         │ style_desc + ref_summary
         ▼
┌─────────────────────────┐
│  llm_client.generate()  │
│  - 有 API Key → 调用 LLM│
│  - 无 API Key → 内置模板 │
│  - 调用失败 → 自动回退   │
└────────┬────────────────┘
         │ 生成的文章内容
         ▼
┌─────────────────────────┐
│  conflict_check         │
│  - Jaccard 相似度计算    │
│  - 连续重复片段检测(≥20字)│
│  - 超阈值 → 重新生成     │
└────────┬────────────────┘
         │ (content, sim_score, conflicts)
         ▼
┌─────────────────────────┐
│  ArticleHistory 存入 DB │
│  + OperationLog 记录    │
└────────┬────────────────┘
         │
         ▼
    返回文章给前端展示
```

各环节关键数据：
- 爬取阶段：原始 HTML → 清洗后纯文本（去噪声标签、广告、版权声明）
- 风格阶段：纯文本 → JSON 风格特征（句式、用词、段落结构、情感基调）
- 生成阶段：主题 + 风格描述 + 参考摘要 → 完整佛学文章（Markdown 格式）
- 校验阶段：生成内容 vs 参考内容 → 相似度分数 + 冲突片段列表
- 风格匹配阶段：生成内容 vs 风格特征词 → 风格匹配度分数（佛学术语命中率 60% + 风格特征匹配 20% + 基础分 20%）

## 8. 风格学习能力设计

### 8.1 学习触发机制

风格学习在以下场景自动触发：

| 触发点 | 代码位置 | 说明 |
|--------|----------|------|
| 爬取新文档后 | `api/article.py` generate 接口 | 爬取 URL 后立即调用 `learn_style_from_doc()` |
| 手动爬取后 | `api/article.py` crawl 接口 | 用户主动爬取后异步学习风格 |

### 8.2 风格特征提取流程

```
新增参考文档 (ReferenceDoc)
        │
        ▼
learn_style_from_doc(db, doc_id)
        │
        ▼
从 DB 读取文档内容 (content)
        │
        ▼
extract_style(content[:2000])
  ├── 有 API Key → LLM 分析风格
  └── 无 API Key → 返回预设风格特征
        │
        ▼
风格特征 JSON 写入 doc.style_features
```

提取的风格特征维度（JSON 结构）：

```json
{
  "句式特征": "以中长句为主，善用排比和对仗，文言白话交融",
  "用词特征": "高频使用般若、菩提、缘起、空性等佛学术语，文言文比例约30%",
  "段落结构": "起承转合分明，每段200-300字，过渡自然流畅",
  "情感基调": "庄重典雅，兼具学术性与亲和力"
}
```

### 8.3 风格模型管理

系统预置 3 种风格模型（`style_model` 表），每种包含：
- `style_name`：风格名称（庄重学术 / 通俗亲和 / 禅意简约）
- `style_features`：详细风格特征描述
- `sample_sentences`：该风格的示例句子
- `source_doc_ids`：关联的参考文档 ID

用户生成文章时可选择风格，系统将风格特征注入 LLM Prompt 的 `style_description` 参数，引导生成符合目标风格的文章。

## 9. 扩展性设计

### 9.1 扩展接口规划

| 扩展方向 | 扩展方式 | 预留接口/设计 |
|----------|----------|---------------|
| 多风格模板 | 新增 `style_model` 记录 | `GET /api/article/styles` 动态返回所有风格，前端自动渲染选项；新增风格只需 INSERT 数据库记录 |
| 多 LLM 供应商 | 修改 `config/settings.py` | `LLM_BASE_URL` 支持任意 OpenAI 兼容接口（如 DeepSeek、通义千问、本地 Ollama） |
| 语音朗读功能 | 新增 `api/tts.py` | 文章生成后返回 `article_id`，可扩展 TTS 接口 `POST /api/tts/{article_id}` 生成音频 |
| 多语言支持 | 扩展 Prompt 模板 | `llm_config.py` 中 Prompt 模板参数化，可按语言切换 |
| 批量生成 | 新增队列机制 | 当前单次生成架构可扩展为 Redis 任务队列 + Worker 异步处理 |
| 管理后台 | 新增 `frontend-admin/` | 后端 API 已按 RESTful 设计，管理端可复用现有接口 + 新增管理接口 |
| 更多爬取源 | 扩展 `crawler.py` | 当前爬取逻辑通用化，支持任意 URL；可扩展 RSS/API 数据源 |

### 9.2 数据库扩展性

- 所有表使用 `BigInteger` 主键，支持大数据量
- `reference_doc.category` 字段预留分类扩展
- `output_rule.rule_type` 支持新增规则类型
- `style_model.source_doc_ids` 支持多文档关联

## 10. 安全策略

### 10.1 用户鉴权

| 层级 | 机制 | 实现 |
|------|------|------|
| 密码存储 | bcrypt 哈希 | `passlib.hash.bcrypt`，不存储明文密码 |
| 身份认证 | JWT Token | `python-jose` 签发，HS256 算法，24 小时过期 |
| 接口保护 | Depends 注入 | 所有业务接口通过 `get_current_user` 依赖注入验证 Token |
| 前端拦截 | Axios 拦截器 | 401 响应自动清除 Token 并跳转登录页 |
| 路由守卫 | Vue Router beforeEach | 未登录用户访问受保护页面自动跳转登录 |

### 10.2 数据加密策略

| 数据类型 | 加密方式 | 说明 |
|----------|----------|------|
| 用户密码 | bcrypt 单向哈希 | 不可逆，每次哈希自动加盐，防彩虹表攻击 |
| JWT Token | HS256 签名 | 使用 `JWT_SECRET` 密钥签名，防篡改 |
| 数据库连接 | 内网通信 | Docker 内部网络，MySQL/Redis 不暴露外网端口 |
| API 传输 | HTTPS（生产环境） | 开发环境 HTTP，生产部署建议 Nginx 配置 SSL 证书 |
| 历史文章/用户设置 | 数据库访问控制 | 通过 `user_id` 隔离，接口层强制校验当前用户身份，防止越权访问 |
| 上传文件 | 类型白名单 | 仅允许 `image/jpeg`、`image/png`、`image/webp`，防止恶意文件上传 |
| 环境变量 | Docker 环境注入 | 敏感配置（DB 密码、JWT 密钥、API Key）通过环境变量注入，不硬编码在代码中 |

说明：历史文章内容和用户设置属于非敏感业务数据，采用数据库访问控制（用户隔离 + 接口鉴权）而非字段级加密，这是同类 Web 应用的标准做法。如需更高安全等级，可扩展 AES 字段加密中间件。

### 10.3 反爬策略

| 策略 | 实现 | 代码位置 |
|------|------|----------|
| UA 伪装 | 模拟 Chrome 浏览器 User-Agent + Accept-Language | `crawler.py` HEADERS |
| 请求频率控制 | 单次生成最多爬取 3 个 URL | `article.py` `req.source_urls[:3]` |
| 超时控制 | 15 秒请求超时，防止阻塞 | `crawler.py` `httpx.AsyncClient(timeout=15)` |
| 重定向跟随 | 自动跟随 301/302 重定向 | `crawler.py` `follow_redirects=True` |
| 错误容忍 | 爬取失败记录日志但不阻断生成流程 | `article.py` try/except ValueError |
| 内容清洗 | 移除噪声标签（script/nav/ad/footer）和噪声 class | `crawler.py` NOISE_TAGS + NOISE_CLASSES |


## 7. 数据流转路径

完整的文章生成数据流转如下：

```
用户输入主题 + 指定参考网站 URL
        │
        ▼
┌─────────────────────────────┐
│  article API /generate      │
│  接收 topic, source_urls,   │
│  style_id                   │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  crawler.py 爬取模块         │
│  1. httpx 异步请求目标 URL   │
│  2. BeautifulSoup 解析 HTML │
│  3. 移除噪声标签/广告/导航   │
│  4. 佛学内容清洗过滤         │
│  5. 存入 reference_doc 表   │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  style_learn.py 风格学习     │
│  1. 读取参考文档内容         │
│  2. 调用 LLM 提取风格特征   │
│  3. 结构化为 JSON            │
│     (句式/用词/段落/情感)    │
│  4. 更新 reference_doc      │
│     .style_features          │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  llm_client.py 文章生成      │
│  1. 组装 System Prompt       │
│     (佛学约束+禁止内容)      │
│  2. 注入风格描述+参考摘要    │
│  3. 调用 LLM 生成文章        │
│  4. 无 API Key → 内置模板    │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  conflict_check.py 冲突校验  │
│  1. jieba 分词               │
│  2. Jaccard 相似度计算       │
│  3. 滑动窗口重复片段检测     │
│  4. 超阈值 → 重新生成        │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  存储 + 响应                 │
│  1. 存入 article_history 表 │
│  2. 记录 operation_log      │
│  3. 返回文章内容+相似度+风格 │
└─────────────────────────────┘
```

## 8. 风格学习能力设计

### 8.1 学习触发机制

风格学习在以下场景自动触发：

| 触发场景 | 入口 | 说明 |
|----------|------|------|
| 爬取新文档 | `article.py → crawl()` | 爬取完成后立即调用 `learn_style_from_doc()` |
| 生成文章时爬取 | `article.py → generate()` | 每个 source_url 爬取后自动学习 |

### 8.2 风格特征提取流程

```
参考文档 content
    │
    ▼
extract_style(content)          ← core/llm_client.py
    │
    ├─ 有 API Key → LLM 提取
    │   Prompt: "分析以下佛学文章的写作风格..."
    │   返回 JSON: {句式特征, 用词特征, 段落结构, 情感基调}
    │
    └─ 无 API Key → 预设风格分析
        返回固定的佛学文献风格特征 JSON
    │
    ▼
存入 reference_doc.style_features (JSON 文本)
```

### 8.3 风格模型管理

`style_model` 表存储 3 种预设风格模型：

| 风格 | 特征维度 | 示例句 |
|------|----------|--------|
| 庄重学术 | 文言白话交融，善用排比对仗 | "般若波罗蜜多，是诸佛之母..." |
| 通俗亲和 | 口语化表达，生活化比喻 | "佛法其实就在我们身边..." |
| 禅意简约 | 短句为主，留白意境 | "风来疏竹，风过而竹不留声..." |

生成文章时通过 `get_style_description(db, style_id)` 获取风格描述，注入 LLM Prompt。

### 8.4 持续学习机制

每次爬取新的参考文档，系统自动：
1. 调用 LLM 提取该文档的风格特征
2. 将特征以 JSON 格式存入 `reference_doc.style_features`
3. 后续生成文章时，可引用该文档的风格特征作为参考

风格模型表 `style_model` 支持手动新增风格，通过 `source_doc_ids` 字段关联多个参考文档。

## 9. 扩展性设计

### 9.1 扩展接口规划

| 扩展方向 | 预留接口/机制 | 实现方式 |
|----------|---------------|----------|
| 多风格模板 | `style_model` 表 + `/api/article/styles` | 新增 style_model 记录即可扩展风格，前端自动展示 |
| 多 LLM 供应商 | `LLM_BASE_URL` + `LLM_MODEL` 环境变量 | 兼容 OpenAI API 格式，可对接 Claude/文心/通义等 |
| 语音功能 | 前端组件插槽 + 后端 API 扩展 | ChatView 输入区域可扩展语音输入组件；后端新增 `/api/article/tts` 接口 |
| 多语言支持 | i18n 预留 + 数据库 `category` 字段 | 参考文档按 category 分类，可扩展藏文/巴利文等 |
| 批量生成 | 队列机制预留 | Redis 可作为任务队列，后端新增 `/api/article/batch` 接口 |
| 用户角色权限 | `user` 表可扩展 `role` 字段 | 当前仅区分普通用户，可扩展管理员/审核员角色 |
| 内容审核 | `output_rule` 表 + 规则引擎 | 已有 4 条输出规则，可动态新增审核规则 |

### 9.2 架构扩展性

- 前后端分离：前端可独立替换为小程序/App
- RESTful API：标准接口设计，便于第三方集成
- Docker 容器化：可水平扩展后端实例，Nginx 负载均衡
- 数据库迁移：SQLAlchemy ORM 支持 Alembic 迁移脚本

## 10. 数据安全策略

### 10.1 密码安全

| 措施 | 实现 | 代码位置 |
|------|------|----------|
| 密码哈希 | bcrypt 单向哈希（passlib） | `core/auth_utils.py → hash_password()` |
| 禁止明文存储 | 数据库仅存 `password_hash` | `db/models.py → User.password_hash` |
| 哈希验证 | `verify_password(plain, hashed)` | `core/auth_utils.py` |

### 10.2 认证与传输安全

| 措施 | 实现 | 说明 |
|------|------|------|
| JWT Token | HS256 签名，24 小时过期 | `core/auth_utils.py → create_access_token()` |
| Token 校验 | 每个受保护接口通过 `Depends(get_current_user)` | 无效/过期 Token 返回 401 |
| CORS 配置 | 允许前端域名跨域访问 | `main.py → CORSMiddleware` |
| Docker 内网 | MySQL/Redis 仅暴露在 Docker 内部网络 | `docker-compose.yml` 未映射 3306/6379 到宿主机 |

### 10.3 敏感数据保护

| 数据类型 | 保护措施 | 说明 |
|----------|----------|------|
| 用户密码 | bcrypt 哈希，不可逆 | 即使数据库泄露也无法还原明文 |
| JWT Secret | 环境变量注入，不硬编码 | `JWT_SECRET` 通过 docker-compose 配置，支持自动生成随机密钥（`secrets.token_urlsafe`） |
| LLM API Key | 环境变量注入，不入库 | `LLM_API_KEY` 仅在运行时读取 |
| 历史文章 | 用户隔离，按 `user_id` 过滤 | 用户只能访问自己的数据 |
| 上传文件 | 文件类型白名单校验 | 仅允许 jpg/png/webp/gif |

### 10.4 数据加密说明

当前项目作为课程作业交付，数据加密策略如下：

- 密码字段：bcrypt 哈希（业界标准，不可逆）
- 传输层：Docker 内部服务间通信走内网，生产环境建议启用 HTTPS（Nginx 配置 SSL 证书）
- 存储层：MySQL 支持 TDE（透明数据加密），当前开发环境未启用，生产环境可通过 MySQL 配置开启
- 历史文章/用户设置等业务数据：通过用户隔离（`user_id` 过滤）保证数据访问安全，未做字段级加密。原因：课程作业场景下，佛学文章内容不属于高敏感数据（如金融/医疗），字段级加密会增加复杂度但收益有限。生产环境如需字段级加密，可在 ORM 层添加 `EncryptedType` 列类型
