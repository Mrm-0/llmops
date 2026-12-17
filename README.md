# LLMOps — AI 应用开发平台

基于 Flask + Vue 3 的一站式 LLMOps 平台，支持可视化编排 Agent 应用、构建知识库、设计工作流、扩展插件工具，并提供应用发布、开放 API、WebApp 与微信公众号等多种落地方式。

## 功能特性

| 模块 | 说明 |
| --- | --- |
| Agent 应用 | 可视化配置提示词、模型、知识库、记忆、插件；支持 Function Call / ReACT 两种 Agent 策略、多轮对话、SSE 流式输出、草稿调试、版本发布与历史回滚 |
| 知识库（RAG） | 上传文档并解析（PDF / Word / Markdown / CSV / HTML 等），自动分段、索引；Weaviate 向量库 + 本地 BGE-M3 嵌入，支持全文 / 语义 / 混合检索 |
| 工作流 | 基于 Vue Flow 的节点式编排（开始 / LLM / 知识库检索 / 工具 / 代码 / HTTP 请求 / 模板转换 / 结束），支持调试与发布 |
| 插件工具 | 内置工具广场、自定义 API 工具（OpenAPI Schema 导入）、插件提供方与图标管理 |
| 应用广场 | 将应用 / 工具发布到广场，支持内置应用模板一键添加到个人空间 |
| 应用发布 | 发布为 WebApp（独立访问链接与 Token）、开放 API（API Key + Bearer 鉴权） |
| 第三方平台 | 微信公众号接入（配置、消息回调、会话映射）【待完善】 |
| 模型管理 | 统一接入 OpenAI / DeepSeek / Moonshot / 智谱，支持自定义 base_url，模型参数与能力（工具调用、图像、多模态）管理 |
| 语音能力 | 应用支持语音转文字（ASR）与文字转语音（TTS） |
| AI 辅助 | 平台内置辅助 Agent（会话助手），支持统计分析与 Token 消耗统计 |
| 账号与鉴权 | 邮箱密码登录 + GitHub OAuth 登录，JWT 鉴权、API Key 管理，个人空间数据隔离 |

## 技术栈

- **后端**：Python 3.12、Flask 3、SQLAlchemy 2、Alembic（Flask-Migrate）、Celery + Redis、Gunicorn、LangChain / LangGraph、Injector（依赖注入）
- **前端**：Vue 3、TypeScript、Vite、Pinia、Vue Router、Arco Design、Tailwind CSS、Vue Flow、ECharts
- **数据与存储**：PostgreSQL（业务库）、Redis（缓存 / Celery Broker）、Weaviate（向量库）、FAISS（本地索引）、腾讯云 COS（文件存储）
- **部署**：Docker Compose + Nginx 反向代理，单一入口 80 端口

## 项目结构

```
llmops/
├── api/                    # Flask 后端
│   ├── app/http/           # 应用入口 app.py、依赖注入 module.py
│   ├── config/             # 配置与默认配置
│   ├── internal/
│   │   ├── core/           # Agent、工作流、检索、记忆、嵌入、工具、向量库
│   │   ├── handler/        # 路由控制器
│   │   ├── service/        # 业务服务层
│   │   ├── model/          # ORM 模型
│   │   ├── schema/         # 请求 / 响应校验
│   │   ├── migration/      # Alembic 数据库迁移
│   │   └── middleware/     # 中间件（鉴权等）
│   ├── pkg/                # 通用工具包（响应、SQLAlchemy、OAuth 等）
│   ├── scripts/            # 运维脚本（下载模型、创建账号、重建索引）
│   ├── docs/               # API 文档、数据库 ER 图、Postman 结构
│   ├── Dockerfile
│   └── requirements.txt
├── ui/                     # Vue 3 前端
│   └── src/views/          # 应用、工作流、知识库、工具、广场、开放 API 等页面
├── docker/
│   ├── docker-compose.yaml # 全栈编排
│   ├── .env.example        # 部署环境变量模板
│   ├── nginx/              # 反向代理配置
│   └── postgres/           # 数据库初始化脚本
└── README.md
```

## 快速部署（Docker Compose）

### 前置条件

- Docker 与 Docker Compose v2
- 建议 4C8G 及以上，磁盘预留 ≥ 15 GB（含 PyTorch、模型与向量库）
- 已安装的模型与文件存储需要：模型默认 BGE-M3（约 2.2 GB），文件上传建议配置腾讯云 COS

### 部署步骤

1. **准备部署配置**

   ```bash
   cp docker/.env.example docker/.env
   ```

   编辑 `docker/.env`，至少填写：

   | 变量 | 说明 |
   | --- | --- |
   | `SERVICE_IP` | 服务器局域网 IP（`ip a` 查看） |
   | `SERVICE_API_PREFIX` | 对外 API 前缀，如 `http://<SERVICE_IP>/api` |
   | `JWT_SECRET_KEY` | JWT 签名密钥（务必修改为随机字符串） |
   | `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | GitHub OAuth App 凭据，回调地址填 `http://<SERVICE_IP>/auth/authorize/github` |
   | `GITHUB_REDIRECT_URI` | `http://<SERVICE_IP>/auth/authorize/github` |
   | `WEAVIATE_API_KEY` | Weaviate 访问密钥（自定义随机值） |
   | `POSTGRES_PASSWORD` / `REDIS_PASSWORD` | 数据库与 Redis 密码（默认 `llmops123456`，生产请修改） |
   | `OPENAI_API_KEY` / `OPENAI_API_BASE` 等 | 各模型提供方的 API Key（OpenAI、DeepSeek、Moonshot、智谱等） |
   | `ASSISTANT_AGENT_ID` | 平台辅助 Agent 对应的应用 ID |
   | `COS_*` | 腾讯云 COS 存储配置（上传文件、解析文档必需） |
   | `GAODE_API_KEY` / `SERPER_API_KEY` | 高德地图、Serper 搜索工具密钥（可选） |

2. **下载嵌入模型**

   模型不随镜像构建与代码仓库分发，首次部署前在宿主机执行：

   ```bash
   pip install huggingface_hub
   python api/scripts/download_model.py
   ```

   模型将下载到 `api/models/bge-m3`，容器运行时只读挂载。

3. **构建并启动**

   ```bash
   cd docker
   docker compose up -d --build
   ```

   启动后容器组成：

   | 容器 | 作用 | 端口 |
   | --- | --- | --- |
   | `llmops-nginx` | 统一入口，转发 `/api` 到后端、其余到前端 | 80 |
   | `llmops-ui` | 前端静态站点 | 内部 3000 |
   | `llmops-api` | Flask API（Gunicorn），启动时自动执行数据库迁移 | 5001 |
   | `llmops-celery` | 异步任务 Worker（文档索引、向量化等） | — |
   | `llmops-db` | PostgreSQL | 5432 |
   | `llmops-redis` | Redis 缓存 / 队列 | 6379 |
   | `llmops-weaviate` | Weaviate 向量库 | 8080 / 50051 |

4. **创建初始账号**

   项目不提供注册页，首次部署需在容器内手动创建账号（或通过 GitHub OAuth 首次登录自动注册）：

   ```bash
   docker compose exec llmops-api \
     python scripts/create_account.py admin@llmops.dev Admin123456 管理员
   ```

   密码规则：8~16 位，至少包含字母与数字。

5. **访问平台**

   浏览器打开 `http://<SERVICE_IP>`，使用创建的账号登录。

### 常用运维命令

```bash
cd docker
docker compose ps                 # 查看容器状态
docker compose logs -f llmops-api # 查看后端日志
docker compose up -d --build      # 更新代码后重建重启
docker compose restart llmops-nginx
```

## 使用说明

### 1. 登录平台

浏览器访问 `http://<SERVICE_IP>`，使用邮箱 + 密码登录；也可点击 GitHub 登录（需配置 GitHub OAuth，首次登录会自动创建账号）。

### 2. 创建并调试 Agent 应用

1. 进入「个人空间 → 应用」，点击创建应用，填写名称、图标、描述。
2. 在编排页配置应用能力：模型与参数、提示词、知识库、长期记忆、对话开场白、建议问题、内容审查、语音（ASR / TTS）、工作流、插件工具。
3. 右侧调试面板可直接对话测试，支持多轮对话、语音输入、查看思考过程与清除调试会话。
4. 调试完成后点击发布生成版本；可在发布历史中查看并回滚到指定版本。

### 3. 构建知识库

1. 进入「个人空间 → 知识库」，创建知识库。
2. 上传文档（支持 PDF、Word、Markdown、CSV、HTML、TXT 等），系统通过 Celery 异步完成解析、分段、向量化并写入 Weaviate。
3. 在文档的片段页查看、编辑、禁用或删除分段，并可用单片段做命中测试。
4. 在 Agent 应用的编排页绑定知识库并配置召回策略（全文 / 语义 / 混合检索）；文档片段状态需为「已完成」后才可被检索。

### 4. 管理插件工具

- **内置工具**：在「插件广场」查看平台内置工具，可直接在应用或工作流中启用。
- **自定义工具**：填写 OpenAPI Schema（在线地址或 JSON 内容），校验通过后保存为 API 工具，即可在 Agent 应用中调用。

### 5. 编排工作流

进入「个人空间 → 工作流」创建工作流，拖拽节点（开始 / LLM / 知识库检索 / 工具 / 代码 / HTTP 请求 / 模板转换 / 结束）并连线，调试运行通过后发布，可绑定到 Agent 应用作为能力使用。

### 6. 发布与集成

- **WebApp**：应用发布后可生成独立访问地址 `http://<SERVICE_IP>/web-apps/<token>`，终端用户无需登录即可对话；支持重新生成 Token 使旧链接失效。
- **开放 API**：在「开放 API → API 密钥」创建密钥，调用时在请求头携带 `Authorization: Bearer <api_key>`：

  ```bash
  curl -N -X POST http://<SERVICE_IP>/api/openapi/chat \
    -H "Authorization: Bearer <api_key>" \
    -H "Content-Type: application/json" \
    -d '{
      "app_id": "<应用ID>",
      "query": "你好",
      "stream": true
    }'
  ```

  可选参数：`end_user_id`（终端用户 ID）、`conversation_id`（指定会话）、`image_urls`（图片 URL 列表）。`stream=true` 返回 SSE 流式事件，`false` 返回完整结果。
- **微信公众号**：接入功能【待完善】。

### 7. 应用广场与统计分析

- 可将自己发布的应用 / 工具提交到应用广场，也可将广场中的内置应用模板一键添加到个人空间。
- 在应用的「分析」页查看对话量、消息数、Token 消耗与响应延迟等统计信息。

## 本地开发

### 后端（api）

```bash
cd api
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # 填写数据库、Redis、Weaviate、模型密钥等
flask --app app.http.app db upgrade
flask run --host=0.0.0.0 --port=5001
```

异步任务（另开终端）：

```bash
celery -A app.http.app.celery worker -P prefork -c 2 --loglevel INFO
```

> 本地开发需要可用的 PostgreSQL、Redis、Weaviate（可直接复用 docker-compose 中的对应服务）。

### 前端（ui）

```bash
cd ui
yarn install
yarn dev        # 启动开发服务器，/api 自动代理到 http://127.0.0.1:5001
yarn build      # 类型检查并构建生产版本
```

## 配置说明

- 后端配置位于 `api/config/config.py` 与 `api/config/default_config.py`，均通过环境变量覆盖。
- 部署用环境变量模板：`docker/.env.example`；本地开发模板：`api/.env.example`。
- 文件存储默认对接腾讯云 COS，需配置 `COS_SECRET_ID` / `COS_SECRET_KEY` / `COS_BUCKET` / `COS_REGION`。
- 向量库默认使用 Weaviate；`api/internal/core/vector_store` 下的 FAISS 索引用于辅助 Agent 的本地检索，索引目录已做数据卷挂载持久化。
- Nginx 通过 Docker 内嵌 DNS 动态解析上游容器，上游容器重建后会自动切换到新地址。

## 相关文档

- 接口文档：`api/docs/01.项目API文档.md`
- 数据库 ER 图：`api/docs/02.LLMOps数据库ER图.drawio`
- 系统架构图：`docker/docker-compose.svg`
