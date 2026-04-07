# 般若文生 - 佛学文章生成智能体

## How to Run

一键启动，无需任何额外配置：

```bash
docker-compose up --build
```

首次启动约需 1-2 分钟（构建镜像 + MySQL 初始化），看到以下日志即表示启动成功：

```
backend-1  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

启动后访问：http://localhost:8081

后台运行加 `-d`：

```bash
docker-compose up --build -d
```

停止服务：

```bash
docker-compose down
```

清除数据重新初始化：

```bash
docker-compose down -v
docker-compose up --build
```

## 服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| frontend-user | 8081 | 用户端前端 (Vue3 + Element Plus) |
| backend | 8000 | 后端 API (FastAPI) |
| mysql | 内部 3306 | MySQL 8.0（仅 Docker 内网，不暴露宿主机） |
| redis | 内部 6379 | Redis 缓存（仅 Docker 内网，不暴露宿主机） |

- 用户端：http://localhost:8081
- API 文档（Swagger）：http://localhost:8000/docs

## 测试账号

| 用户名 | 密码 | 说明 |
|--------|------|------|
| admin | test123456 | 管理员，已有 3 篇历史文章 |
| testuser | test123456 | 测试用户，已有 2 篇历史文章 |

也可通过注册页面创建新账号（用户名 ≥ 3 位，密码 ≥ 6 位）。

## 预置数据

系统启动后自动初始化以下真实中文数据：

| 数据类型 | 数量 | 说明 |
|----------|------|------|
| 测试用户 | 2 | admin（管理员）、testuser（测试用户），密码均为 test123456 |
| 用户设置 | 2 | 每个用户的默认个性化设置（宣纸背景、思源宋体、檀木棕主题） |
| 风格模型 | 3 | 庄重学术、通俗亲和、禅意简约 |
| 参考文档 | 3 | 心经解读、六祖惠能、因果业力（含完整内容和风格分析） |
| 输出规则 | 4 | 术语规范、内容合规、风格一致、引用规范 |
| 历史文章 | 5 | admin 3 篇 + testuser 2 篇（完整佛学文章，非占位符） |
| 操作日志 | 10 | 注册、登录、生成文章、更新设置等操作记录 |


## 预置数据

系统启动后自动初始化以下真实中文数据（非乱码、非占位符）：

| 数据类型 | 数量 | 内容 |
|----------|------|------|
| 测试用户 | 2 | admin（管理员）、testuser（测试用户） |
| 用户设置 | 2 | 每个用户的默认个性化设置 |
| 风格模型 | 3 | 庄重学术、通俗亲和、禅意简约 |
| 参考文档 | 3 | 《心经》解读、六祖惠能顿悟法门、因果业力与修行（含完整中文内容和风格分析 JSON） |
| 输出规则 | 4 | 术语规范、内容合规、风格一致、引用规范 |
| 历史文章 | 5 | admin 3 篇 + testuser 2 篇（每篇均为完整佛学文章，含标题、引言、正文、结语） |
| 操作日志 | 10 | 注册、登录、生成文章、更新设置等操作记录 |

## 质检测试指南

### 一、启动验证

```bash
# 1. 构建并启动（前台模式，可直接看日志）
docker-compose up --build

# 2. 另开终端，查看服务状态（确认 4 个服务均为 running/healthy）
docker-compose ps

# 3. 验证后端健康检查
curl http://localhost:8000/api/health
# 预期返回: {"status":"ok","service":"buddha-article-agent"}

# 4. 浏览器访问前端
open http://localhost:8081
```

### 二、功能测试清单

#### 1. 用户认证
- [ ] 访问 http://localhost:8081 ，自动跳转到登录页
- [ ] 使用 `admin` / `test123456` 登录，验证成功跳转到主页
- [ ] 退出登录，使用 `testuser` / `test123456` 登录
- [ ] 退出登录，点击注册，创建新账号并自动登录
- [ ] 输入已存在的用户名注册，验证提示"用户名已存在"

#### 2. 文章生成（核心功能）
- [ ] 在对话页面输入主题（如"论因果业力的现实意义"），点击发送
- [ ] 验证系统生成完整的佛学文章（含标题、引言、正文、结语）
- [ ] 验证文章内容包含佛学术语和经典引用（《金刚经》《中论》《坛经》等）
- [ ] 验证文章下方显示风格匹配度百分比
- [ ] 输入主题并添加参考网站 URL，验证爬取和生成流程
- [ ] 验证生成的文章自动保存到历史记录

#### 3. 风格系统
- [ ] 在对话页面查看可选风格下拉（庄重学术、通俗亲和、禅意简约）
- [ ] 选择不同风格生成文章，对比风格差异
- [ ] 验证风格名称显示为正常中文（非乱码）

#### 4. 历史记录
- [ ] 使用 `admin` 登录，进入历史记录页面，验证显示 3 篇预置文章
- [ ] 点击任意文章卡片，查看文章详情（弹窗展示完整内容）
- [ ] 切换到 `testuser` 登录，验证显示 2 篇预置文章（用户数据隔离）
- [ ] 测试删除功能，确认弹出自定义确认弹窗
- [ ] 验证分页功能正常

#### 5. 个性化设置
- [ ] 进入设置页面，验证显示默认设置
- [ ] 切换背景预设（宣纸、竹青、墨韵、云白、莲粉），验证预览区域实时变化
- [ ] 修改字体和字号，验证预览效果
- [ ] 切换主题色，验证颜色变化
- [ ] 点击保存，验证提示"设置已保存"
- [ ] 刷新页面，验证设置已持久化

#### 6. UI/UX 验证
- [ ] 登录页有禅意动画背景和装饰汉字
- [ ] 页面切换有过渡动画
- [ ] 操作成功/失败有自定义 Toast 提示（非浏览器原生弹窗）
- [ ] 删除操作使用自定义确认弹窗（非浏览器 confirm）
- [ ] 历史记录卡片有交错入场动画
- [ ] 时间显示为中文格式（如 2026年02月18日 10:30）
- [ ] 空状态显示自定义提示（非 Element Plus 默认空状态）

### 三、API 接口测试

可通过 Swagger 文档（http://localhost:8000/docs）直接测试，或使用以下 curl 命令：

```bash
# 健康检查
curl http://localhost:8000/api/health

# 注册新用户
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"qatest","password":"test123456","nickname":"质检员"}'

# 登录（获取 token）
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"test123456"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 获取用户信息
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer $TOKEN"

# 生成文章
curl -X POST http://localhost:8000/api/article/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"topic":"论禅宗的顿悟法门","source_urls":[]}'

# 获取风格列表（验证中文正常显示）
curl http://localhost:8000/api/article/styles \
  -H "Authorization: Bearer $TOKEN"

# 获取历史记录
curl "http://localhost:8000/api/history/?page=1&size=10" \
  -H "Authorization: Bearer $TOKEN"

# 获取设置
curl http://localhost:8000/api/setting/ \
  -H "Authorization: Bearer $TOKEN"
```

### 四、单元测试

```bash
# 安装测试依赖
pip3 install greenlet aiosqlite pytest pytest-asyncio httpx jieba

# 运行全部 46 个测试用例
MYSQL_HOST=localhost REDIS_HOST=localhost python3 -m pytest backend/tests/test_api.py -v
```

预期结果：`46 passed`

## 智能生成引擎

系统内置佛学知识引擎，具备独立的文章生成能力：

- 完整文章结构（引言 → 缘起性空 → 修行实践 → 当代意义 → 结语）
- 引用真实佛教经典（《金刚经》《中论》《大智度论》《坛经》）
- 根据用户输入主题动态组织内容
- 三种风格模型（庄重学术、通俗亲和、禅意简约）
- 风格分析基于真实文献特征数据

如需使用外部大模型增强生成效果，在 `docker-compose.yml` 中配置环境变量：

```yaml
environment:
  LLM_API_KEY: your-api-key
  LLM_BASE_URL: https://api.openai.com/v1
  LLM_MODEL: gpt-4o-mini
```

## 数据安全策略

| 数据类型 | 保护方式 | 说明 |
|----------|----------|------|
| 用户密码 | bcrypt 单向哈希 | 不可逆，自动加盐，防彩虹表 |
| JWT Token | HS256 签名 | 密钥通过环境变量注入，24 小时过期 |
| 数据库 | Docker 内网 | MySQL/Redis 仅 Docker 内部通信，不暴露宿主机 |
| 用户数据隔离 | user_id 校验 | 历史记录、设置等按用户隔离，防越权访问 |
| 文件上传 | 类型白名单 | 仅允许 jpeg/png/webp |
| 敏感配置 | 环境变量注入 | DB 密码、JWT 密钥、API Key 均通过环境变量配置 |

## 项目架构

```
├── backend/              # FastAPI 后端
│   ├── api/              # 接口层（auth/article/setting/history）
│   ├── core/             # 核心业务（爬虫、LLM、风格学习、冲突校验）
│   ├── config/           # 配置（环境变量、Prompt 模板）
│   ├── db/               # 数据层（ORM 模型、Pydantic Schema）
│   ├── tests/            # 测试（46 个用例）
│   ├── schema.sql        # 建表 + 初始化数据（真实中文）
│   └── Dockerfile
├── frontend-user/        # Vue3 用户端
│   ├── src/
│   │   ├── api/          # Axios 接口封装
│   │   ├── components/   # 自定义组件（7 个）
│   │   ├── store/        # Pinia 状态管理
│   │   ├── views/        # 页面（5 个）
│   │   ├── styles/       # SCSS 样式系统
│   │   └── router/       # 路由（含登录守卫）
│   └── Dockerfile
├── docs/
│   ├── project_design.md # 设计文档
│   └── test_report.md    # 测试报告
├── docker-compose.yml    # 一键部署
└── README.md
```

## 交付物清单

| 序号 | 交付物 | 路径 | 说明 |
|------|--------|------|------|
| 1 | 项目说明 | `README.md` | 启动方式、测试指南、服务说明 |
| 2 | 设计文档 | `docs/project_design.md` | 架构、接口、模块拆解、风险清单 |
| 3 | 后端代码 | `backend/` | FastAPI 完整实现 |
| 4 | 前端代码 | `frontend-user/` | Vue3 完整实现 |
| 5 | 数据库脚本 | `backend/schema.sql` | 建表 + 真实中文初始化数据 |
| 6 | 单元测试 | `backend/tests/test_api.py` | 46 个测试用例，全部通过 |
| 7 | 部署配置 | `docker-compose.yml` | 一键部署，零配置启动 |
| 8 | 测试报告 | `docs/test_report.md` | 46 用例明细、覆盖范围 |
## 质检测试指南

### 一、启动验证

```bash
# 1. 一键构建并启动（前台模式，可直接看日志）
docker-compose up --build

# 2. 等待看到 "Uvicorn running on http://0.0.0.0:8000" 即启动完成

# 3. 浏览器访问
open http://localhost:8081
```

如需后台运行并检查状态：

```bash
docker-compose up --build -d
docker-compose ps          # 确认 4 个服务均为 running/healthy
curl http://localhost:8000/api/health
# 预期返回: {"status":"ok","service":"buddha-article-agent"}
```

### 二、功能测试清单

#### 1. 用户认证
- [ ] 访问 http://localhost:8081 ，自动跳转到登录页
- [ ] 使用 `admin` / `test123456` 登录，验证成功跳转到主页
- [ ] 退出登录，使用 `testuser` / `test123456` 登录
- [ ] 退出登录，点击注册，创建新账号并自动登录
- [ ] 输入已存在的用户名注册，验证提示"用户名已存在"

#### 2. 文章生成（核心功能）
- [ ] 在对话页面输入主题（如"论因果业力的现实意义"），点击发送
- [ ] 验证系统生成完整的佛学文章（含标题、引言、正文、结语）
- [ ] 验证文章内容包含佛学术语和经典引用
- [ ] 验证文章下方显示"风格匹配度 XX.X%"标签
- [ ] 输入主题并添加参考网站 URL，验证爬取和生成流程
- [ ] 验证生成的文章自动保存到历史记录

#### 3. 历史记录
- [ ] 使用 `admin` 登录，进入历史记录页面，验证显示 3 篇预置文章
- [ ] 点击任意文章卡片，查看文章详情（弹窗展示完整内容）
- [ ] 切换到 `testuser` 登录，验证显示 2 篇预置文章（用户数据隔离）
- [ ] 测试删除功能，确认弹出自定义确认弹窗
- [ ] 验证所有中文内容显示正常，无乱码

#### 4. 个性化设置
- [ ] 进入设置页面，验证显示默认设置
- [ ] 切换背景预设（宣纸、竹青、墨韵、云白、莲粉），验证预览区域实时变化
- [ ] 修改字体和字号，验证预览效果
- [ ] 切换主题色，验证颜色变化
- [ ] 点击保存，验证提示"设置已保存"
- [ ] 刷新页面，验证设置已持久化

#### 5. 风格系统
- [ ] 在文章生成页面查看可选风格（庄重学术、通俗亲和、禅意简约）
- [ ] 验证风格名称为正常中文，无乱码
- [ ] 选择不同风格生成文章，对比风格差异

#### 6. UI/UX 验证
- [ ] 登录页有禅意动画背景和装饰汉字
- [ ] 页面切换有过渡动画
- [ ] 操作成功/失败有自定义 Toast 提示（非浏览器原生弹窗）
- [ ] 删除操作使用自定义确认弹窗（非浏览器 confirm）
- [ ] 历史记录卡片有交错入场动画
- [ ] 时间显示为中文格式（如 2026年02月18日 10:30）
- [ ] 空状态显示自定义提示

### 三、API 接口测试

可通过 Swagger 文档（http://localhost:8000/docs）直接测试，或使用以下 curl 命令：

```bash
# 健康检查
curl http://localhost:8000/api/health

# 注册新用户
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"qatest","password":"test123456","nickname":"质检员"}'

# 登录（获取 token）
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"test123456"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 获取用户信息
curl http://localhost:8000/api/auth/me -H "Authorization: Bearer $TOKEN"

# 生成文章
curl -X POST http://localhost:8000/api/article/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"topic":"论禅宗的顿悟法门","source_urls":[]}'

# 获取风格列表（验证中文无乱码）
curl http://localhost:8000/api/article/styles -H "Authorization: Bearer $TOKEN"

# 获取历史记录
curl "http://localhost:8000/api/history/?page=1&size=10" -H "Authorization: Bearer $TOKEN"

# 获取设置
curl http://localhost:8000/api/setting/ -H "Authorization: Bearer $TOKEN"
```

### 四、单元测试

```bash
# 安装测试依赖
pip3 install greenlet aiosqlite pytest pytest-asyncio httpx jieba

# 运行全部 46 个测试用例
MYSQL_HOST=localhost REDIS_HOST=localhost python3 -m pytest backend/tests/test_api.py -v
```

预期结果：`46 passed`

## 智能生成引擎

系统内置佛学知识引擎，具备独立的文章生成能力：

- 完整文章结构（引言 → 缘起性空 → 修行实践 → 当代意义 → 结语）
- 引用真实佛教经典（《金刚经》《中论》《大智度论》《坛经》）
- 根据用户输入主题动态生成内容
- 支持三种风格：庄重学术、通俗亲和、禅意简约

如需使用外部大模型增强生成效果，在 `docker-compose.yml` 中配置环境变量：

```yaml
environment:
  LLM_API_KEY: your-api-key
  LLM_BASE_URL: https://api.openai.com/v1
  LLM_MODEL: gpt-4o-mini
```

## 数据安全策略

| 数据类型 | 保护方式 | 说明 |
|----------|----------|------|
| 用户密码 | bcrypt 单向哈希 | 不可逆，自动加盐，防彩虹表 |
| JWT Token | HS256 签名 | 密钥通过环境变量注入，支持自动生成随机密钥，24 小时过期 |
| 数据库连接 | Docker 内网 | MySQL/Redis 仅在 Docker 内部网络通信，不暴露外网 |
| 用户数据隔离 | 接口层 user_id 校验 | 历史记录、设置等按用户隔离，防越权访问 |
| 文件上传 | 类型白名单 | 仅允许 jpeg/png/webp，防恶意文件 |
| 敏感配置 | 环境变量注入 | DB 密码、JWT 密钥、API Key 均通过环境变量配置 |

## 项目架构

```
├── backend/              # FastAPI 后端
│   ├── api/              # 接口层（auth/article/setting/history）
│   ├── core/             # 核心业务（爬虫、LLM、风格学习、冲突校验、异常处理）
│   ├── config/           # 配置（环境变量、Prompt 模板）
│   ├── db/               # 数据层（ORM 模型、Pydantic Schema）
│   ├── tests/            # 测试（46 个用例）
│   ├── schema.sql        # 建表语句 + 初始化数据
│   └── Dockerfile
├── frontend-user/        # Vue3 用户端
│   ├── src/
│   │   ├── api/          # Axios 接口封装
│   │   ├── components/   # 自定义组件（7 个）
│   │   ├── store/        # Pinia 状态管理
│   │   ├── views/        # 页面（5 个）
│   │   ├── styles/       # SCSS 样式系统
│   │   └── utils/        # 工具函数
│   └── Dockerfile
├── docs/                 # 文档
│   ├── project_design.md # 设计文档
│   └── test_report.md    # 测试报告
├── docker-compose.yml    # 一键部署
└── README.md
```

## 交付物清单

| 序号 | 交付物 | 路径 | 说明 |
|------|--------|------|------|
| 1 | 项目说明文档 | `README.md` | 启动方式、测试指南、服务说明 |
| 2 | 设计文档 | `docs/project_design.md` | 架构、模块拆解、数据流转、安全策略 |
| 3 | 后端代码 | `backend/` | FastAPI 完整实现 |
| 4 | 前端代码 | `frontend-user/` | Vue3 完整实现（5 页面 + 7 组件） |
| 5 | 数据库脚本 | `backend/schema.sql` | 建表 + 真实中文初始化数据 |
| 6 | 单元测试 | `backend/tests/test_api.py` | 46 个测试用例，全部通过 |
| 7 | 部署配置 | `docker-compose.yml` | 一键部署，零配置启动 |
| 8 | 测试报告 | `docs/test_report.md` | 46 用例明细、覆盖范围 |

## 题目内容

佛学文章生成智能体开发，核心需求包括：

1. 指定网站内容爬取与优先引用
2. 佛学写作风格模仿与学习（庄重学术、通俗亲和、禅意简约三种风格）
3. 内容冲突校验（Jaccard 相似度 + 连续重复片段检测）
4. 个性化设置（背景、字体、主题色）
5. 历史记录管理
6. JWT 用户认证

技术栈：Vue 3 + Vite + Element Plus + SCSS + Pinia（前端）、FastAPI + SQLAlchemy Async + MySQL 8.0 + Redis（后端）

项目标签：label-00744
