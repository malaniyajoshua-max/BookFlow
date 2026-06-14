# BookFlow

BookFlow 是一个前后端分离的图书馆管理系统，包含普通管理员端、超级管理员端、读者端和 FastAPI 后端。系统覆盖馆藏、借阅、预约、读者、通知、任务、数据分析、审计治理和 BookFlow AI。

## 目录结构

```text
backend/                    FastAPI 后端、数据库模型、业务服务、AI 工具和运行入口
frontend/bookflow-admin/    普通管理员端
frontend/bookflow_superadmin/ 超级管理员端
frontend/user/              读者端
frontend/common/            三个前端共享的 HTTP、登录、格式化、标签和类型工具
scripts/                    数据一致性、业务链审计、截图和导入辅助脚本
tests/                      后端核心回归测试
```

运行数据库、上传文件、构建产物、依赖目录和本地截图不进入 Git 仓库。

## 后端运行

```bash
cd backend
python -m pip install -e .
python -m uvicorn bookflow_core.main:app --host 127.0.0.1 --port 8000 --reload
```

必要环境变量参考 `backend/.env.example`。本地默认数据库为 `backend/data/bookflow.db`。

## 前端运行

三个前端应用分别安装和启动：

```bash
cd frontend/bookflow-admin
npm install
npm run dev
```

```bash
cd frontend/bookflow_superadmin
npm install
npm run dev
```

```bash
cd frontend/user
npm install
npm run dev
```

默认 API 地址为 `/api`，本地联调可通过 `VITE_API_BASE_URL` 指向后端。

## 线上部署

线上运行需要配置后端密钥、CORS 白名单、前端生产 API 地址、反向代理和进程托管。参考 `docs/deployment.md`，并按需改写 `deploy/nginx/bookflow.conf.example` 与 `deploy/systemd/bookflow-backend.service.example`。

## AI 架构

BookFlow AI 使用 OpenAI-compatible Chat Completions 接口。后端会先把多轮对话改写为独立请求 `standalone_request`，再让模型基于工具 schema 规划工具调用，最后基于工具结果生成回答。

管理员端和读者端都使用这个“语言理解 -> 工具规划 -> 权限校验 -> 执行 -> 有依据回答”的链路，避免在前端或服务层为单个截图、关键词或固定问法写特例。

关键环境变量：

```text
BOOKFLOW_AI_ENGINE_BASE_URL
BOOKFLOW_AI_ENGINE_API_KEY
BOOKFLOW_AI_ENGINE_NAME
```

## 验证

```bash
python -m pytest tests/core
python scripts/check_data_consistency.py
python scripts/audit_business_chains.py
```

前端构建：

```bash
cd frontend/bookflow-admin && npm run build
cd ../bookflow_superadmin && npm run build
cd ../user && npm run build
```

## Git 提交边界

应提交源代码、测试、必要脚本、README 和配置示例。不要提交：

- `backend/data/*.db`
- `backend/data/uploads/`
- `node_modules/`
- `dist/`
- `artifacts/`
- `screenshots/`
- `.pytest_cache/`
- `.env`
