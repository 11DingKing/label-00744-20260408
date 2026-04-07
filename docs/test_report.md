# 佛学文章生成智能体 - 测试报告

## 1. 测试概述

| 项目 | 内容 |
|------|------|
| 项目名称 | 般若文生 - 佛学文章生成智能体 |
| 测试日期 | 2026-02-21 |
| 测试环境 | macOS / Python 3.11.9 / pytest 8.3.4 / SQLite 内存数据库 |
| 测试文件 | `backend/tests/test_api.py` |
| 测试框架 | pytest + pytest-asyncio + httpx (AsyncClient) |
| 总用例数 | 46 |
| 通过数 | 46 |
| 失败数 | 0 |
| 通过率 | 100% |

## 2. 测试架构

- 使用 SQLite 内存数据库替代 MySQL，无需外部依赖即可运行
- 通过 `_patch_bigint_columns()` 将 BigInteger 主键替换为 Integer，解决 SQLite 兼容性
- Mock Redis 缓存操作（`cache_set` / `cache_get` / `cache_delete`）
- Mock LLM 调用和网站爬取，隔离外部依赖
- 每个测试前自动重建数据库表，测试间完全隔离

## 3. 测试结果明细

### 3.1 健康检查（1 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| H-01 | GET /api/health | 返回 `{"status":"ok"}` | ✅ PASSED |

### 3.2 用户认证（10 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| A-01 | 注册成功 | 201，返回 token | ✅ PASSED |
| A-02 | 重复用户名注册 | 400，提示已存在 | ✅ PASSED |
| A-03 | 用户名过短（<3位） | 422，参数校验失败 | ✅ PASSED |
| A-04 | 密码过短（<6位） | 422，参数校验失败 | ✅ PASSED |
| A-05 | 登录成功 | 200，返回 token | ✅ PASSED |
| A-06 | 错误密码登录 | 401，密码错误 | ✅ PASSED |
| A-07 | 不存在用户登录 | 401，用户不存在 | ✅ PASSED |
| A-08 | 获取用户信息 | 200，返回用户详情 | ✅ PASSED |
| A-09 | 无 Token 访问 | 401，未认证 | ✅ PASSED |
| A-10 | 无效 Token 访问 | 401，Token 无效 | ✅ PASSED |

### 3.3 个性化设置（4 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| S-01 | 获取默认设置 | 200，返回默认值 | ✅ PASSED |
| S-02 | 更新设置 | 200，设置已更新 | ✅ PASSED |
| S-03 | 字号越界校验 | 422，参数校验失败 | ✅ PASSED |
| S-04 | 无认证访问设置 | 401 | ✅ PASSED |

### 3.4 历史记录（8 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| HI-01 | 空列表查询 | 200，total=0 | ✅ PASSED |
| HI-02 | 有数据列表查询 | 200，返回记录 | ✅ PASSED |
| HI-03 | 获取详情 | 200，返回完整内容 | ✅ PASSED |
| HI-04 | 获取不存在记录 | 404 | ✅ PASSED |
| HI-05 | 删除记录 | 200，删除成功 | ✅ PASSED |
| HI-06 | 删除不存在记录 | 404 | ✅ PASSED |
| HI-07 | 分页查询 | 200，分页正确 | ✅ PASSED |
| HI-08 | 无认证访问 | 401 | ✅ PASSED |

### 3.5 文章生成（8 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| AR-01 | 获取风格列表（空） | 200，空数组 | ✅ PASSED |
| AR-02 | 获取风格列表（有数据） | 200，返回风格 | ✅ PASSED |
| AR-03 | 生成文章（无 URL） | 200，返回文章内容 | ✅ PASSED |
| AR-04 | 生成文章（有 URL） | 200，含爬取+生成 | ✅ PASSED |
| AR-05 | 主题为空校验 | 422 | ✅ PASSED |
| AR-06 | 爬取成功 | 200，返回文档信息 | ✅ PASSED |
| AR-07 | 爬取 URL 校验 | 422 | ✅ PASSED |
| AR-08 | 无认证访问 | 401 | ✅ PASSED |

### 3.6 文件上传（2 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| U-01 | 上传 PNG 背景图 | 200，返回文件路径 | ✅ PASSED |
| U-02 | 上传非图片文件 | 400，类型不允许 | ✅ PASSED |

### 3.7 核心模块（7 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| C-01 | 冲突检测（无参考） | 相似度 0.0 | ✅ PASSED |
| C-02 | 冲突检测（有参考） | 返回相似度分数 | ✅ PASSED |
| C-03 | 冲突检测（完全相同） | 相似度 1.0 | ✅ PASSED |
| C-04 | 佛学内容清洗 | 过滤版权/短行 | ✅ PASSED |
| C-05 | 密码 bcrypt 哈希 | 哈希后可验证 | ✅ PASSED |
| C-06 | JWT Token 生成 | 可解码出用户名 | ✅ PASSED |
| C-07 | 无效 JWT Token | 抛出异常 | ✅ PASSED |

### 3.8 性能测试（3 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| P-01 | 文章生成接口响应时间 | ≤ 3s | ✅ PASSED |
| P-02 | 健康检查接口响应时间 | ≤ 3s | ✅ PASSED |
| P-03 | 历史记录列表接口响应时间 | ≤ 3s | ✅ PASSED |

### 3.9 端到端集成测试（3 用例）

| 编号 | 用例 | 预期 | 结果 |
|------|------|------|------|
| E2E-01 | 生成文章（无URL，无Mock） | 内置引擎→冲突校验→存储→历史可查 | ✅ PASSED |
| E2E-02 | 爬取→风格学习→生成（仅Mock网络层） | 真实爬取清洗→风格学习→内置引擎生成→冲突校验 | ✅ PASSED |
| E2E-03 | 风格匹配度真实性验证 | 分数在 [0,1] 区间，无硬性截断 | ✅ PASSED |

## 4. 运行输出

```
$ MYSQL_HOST=localhost REDIS_HOST=localhost python3 -m pytest backend/tests/test_api.py -v

backend/tests/test_api.py::TestHealth::test_health PASSED
backend/tests/test_api.py::TestAuth::test_register_success PASSED
backend/tests/test_api.py::TestAuth::test_register_duplicate PASSED
backend/tests/test_api.py::TestAuth::test_register_validation_short_username PASSED
backend/tests/test_api.py::TestAuth::test_register_validation_short_password PASSED
backend/tests/test_api.py::TestAuth::test_login_success PASSED
backend/tests/test_api.py::TestAuth::test_login_wrong_password PASSED
backend/tests/test_api.py::TestAuth::test_login_nonexistent_user PASSED
backend/tests/test_api.py::TestAuth::test_get_me PASSED
backend/tests/test_api.py::TestAuth::test_get_me_no_token PASSED
backend/tests/test_api.py::TestAuth::test_get_me_invalid_token PASSED
backend/tests/test_api.py::TestSetting::test_get_default_setting PASSED
backend/tests/test_api.py::TestSetting::test_update_setting PASSED
backend/tests/test_api.py::TestSetting::test_update_setting_validation PASSED
backend/tests/test_api.py::TestSetting::test_setting_no_auth PASSED
backend/tests/test_api.py::TestHistory::test_list_history_empty PASSED
backend/tests/test_api.py::TestHistory::test_list_history_with_data PASSED
backend/tests/test_api.py::TestHistory::test_get_history_detail PASSED
backend/tests/test_api.py::TestHistory::test_get_history_not_found PASSED
backend/tests/test_api.py::TestHistory::test_delete_history PASSED
backend/tests/test_api.py::TestHistory::test_delete_history_not_found PASSED
backend/tests/test_api.py::TestHistory::test_history_pagination PASSED
backend/tests/test_api.py::TestHistory::test_history_no_auth PASSED
backend/tests/test_api.py::TestArticle::test_get_styles PASSED
backend/tests/test_api.py::TestArticle::test_get_styles_with_data PASSED
backend/tests/test_api.py::TestArticle::test_generate_article_no_urls PASSED
backend/tests/test_api.py::TestArticle::test_generate_article_with_urls PASSED
backend/tests/test_api.py::TestArticle::test_generate_article_validation PASSED
backend/tests/test_api.py::TestArticle::test_crawl_success PASSED
backend/tests/test_api.py::TestArticle::test_crawl_validation PASSED
backend/tests/test_api.py::TestArticle::test_article_no_auth PASSED
backend/tests/test_api.py::TestUpload::test_upload_background PASSED
backend/tests/test_api.py::TestUpload::test_upload_invalid_type PASSED
backend/tests/test_api.py::TestCoreModules::test_conflict_check_no_refs PASSED
backend/tests/test_api.py::TestCoreModules::test_conflict_check_with_refs PASSED
backend/tests/test_api.py::TestCoreModules::test_conflict_check_identical PASSED
backend/tests/test_api.py::TestCoreModules::test_clean_buddhist_content PASSED
backend/tests/test_api.py::TestCoreModules::test_password_hash PASSED
backend/tests/test_api.py::TestCoreModules::test_jwt_token PASSED
backend/tests/test_api.py::TestCoreModules::test_jwt_invalid_token PASSED
backend/tests/test_api.py::TestPerformance::test_generate_article_response_time PASSED
backend/tests/test_api.py::TestPerformance::test_health_response_time PASSED
backend/tests/test_api.py::TestPerformance::test_history_list_response_time PASSED
backend/tests/test_api.py::TestEndToEnd::test_e2e_generate_no_urls PASSED
backend/tests/test_api.py::TestEndToEnd::test_e2e_generate_with_crawl PASSED
backend/tests/test_api.py::TestEndToEnd::test_e2e_style_match_reflects_content PASSED

======================== 46 passed, 1 warning in 8.35s =========================
```

## 5. 已知问题

| 编号 | 级别 | 描述 | 状态 |
|------|------|------|------|
| W-01 | 低 | passlib `crypt` 模块在 Python 3.13 中将被移除（DeprecationWarning） | 不影响功能，后续可迁移到 `bcrypt` 库 |

## 6. 测试覆盖范围

| 维度 | 覆盖情况 |
|------|----------|
| API 接口 | 全部 13 个接口均有测试覆盖 |
| 认证鉴权 | 正常登录、错误密码、无 Token、无效 Token |
| 参数校验 | 用户名/密码长度、主题为空、URL 格式、字号范围 |
| 业务逻辑 | 文章生成、爬取、风格学习、冲突校验、历史 CRUD |
| 错误处理 | 404 不存在、401 未认证、422 参数错误、400 业务错误 |
| 核心算法 | Jaccard 相似度、重复片段检测、内容清洗、密码哈希、JWT |
| 文件上传 | 合法图片上传、非法文件类型拦截 |
| 性能验证 | 文章生成、健康检查、历史列表接口响应时间 ≤ 3s |
| 端到端集成 | 无 Mock 内置引擎生成全链路、爬取→风格学习→生成联调、风格匹配度真实性 |

## 7. 运行方式

```bash
# 安装依赖
pip3 install greenlet aiosqlite pytest pytest-asyncio httpx jieba

# 运行测试
MYSQL_HOST=localhost REDIS_HOST=localhost python3 -m pytest backend/tests/test_api.py -v
```
