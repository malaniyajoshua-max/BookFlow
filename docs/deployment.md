# BookFlow 线上部署说明

这份说明覆盖最小可用的线上部署方式：FastAPI 后端由 systemd 托管，三个 Vite 前端构建为静态文件，nginx 负责 HTTPS、静态文件和 `/api` 反向代理。

## 1. 后端环境变量

在服务器上复制并编辑后端配置：

```bash
cd /srv/bookflow/backend
cp .env.example .env
```

生产环境至少需要设置：

```text
BOOKFLOW_ENV=production
BOOKFLOW_SECRET_KEY=<long-random-secret>
BOOKFLOW_DATABASE_URL=sqlite:///./data/bookflow.db
```

如果前端通过同一个域名的 `/api` 访问后端，`BOOKFLOW_CORS_ALLOW_ORIGINS` 可以留空。如果前端和后端分属不同域名，则填写逗号分隔的前端域名：

```text
BOOKFLOW_CORS_ALLOW_ORIGINS=https://reader.bookflow.example.com,https://admin.bookflow.example.com,https://superadmin.bookflow.example.com
BOOKFLOW_CORS_ALLOW_ORIGIN_REGEX=
```

AI 和邮件能力需要另外填写：

```text
BOOKFLOW_AI_ENGINE_BASE_URL=https://example.com/compatible-mode/v1
BOOKFLOW_AI_ENGINE_API_KEY=<api-key>
BOOKFLOW_AI_ENGINE_NAME=<model-name>
BOOKFLOW_SMTP_HOST=smtp.example.com
BOOKFLOW_SMTP_PORT=465
BOOKFLOW_SMTP_USER=bookflow@example.com
BOOKFLOW_SMTP_PASSWORD=<smtp-password-or-app-code>
BOOKFLOW_SMTP_FROM=bookflow@example.com
```

## 2. 安装并启动后端

```bash
cd /srv/bookflow/backend
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m uvicorn bookflow_core.main:app --host 127.0.0.1 --port 8000
```

确认后端健康检查可用：

```bash
curl http://127.0.0.1:8000/health
```

长期运行建议使用 `deploy/systemd/bookflow-backend.service.example`：

```bash
sudo cp /srv/bookflow/deploy/systemd/bookflow-backend.service.example /etc/systemd/system/bookflow-backend.service
sudo systemctl daemon-reload
sudo systemctl enable --now bookflow-backend
sudo systemctl status bookflow-backend
```

## 3. 构建前端

三个前端默认使用同源 `/api`，适合配合 nginx 反代：

```bash
cd /srv/bookflow/frontend/bookflow-admin
cp .env.example .env.production
npm ci
npm run build

cd /srv/bookflow/frontend/bookflow_superadmin
cp .env.example .env.production
npm ci
npm run build

cd /srv/bookflow/frontend/user
cp .env.example .env.production
npm ci
npm run build
```

如果 API 单独部署在 `https://api.bookflow.example.com`，把每个前端的 `.env.production` 改成：

```text
VITE_API_BASE_URL=https://api.bookflow.example.com
```

同时后端 `.env` 必须配置 `BOOKFLOW_CORS_ALLOW_ORIGINS`。

## 4. 配置 nginx

复制并改写域名与静态文件路径：

```bash
sudo cp /srv/bookflow/deploy/nginx/bookflow.conf.example /etc/nginx/sites-available/bookflow.conf
sudo ln -s /etc/nginx/sites-available/bookflow.conf /etc/nginx/sites-enabled/bookflow.conf
sudo nginx -t
sudo systemctl reload nginx
```

示例配置会把：

- `reader.bookflow.example.com` 指向 `frontend/user/dist`
- `admin.bookflow.example.com` 指向 `frontend/bookflow-admin/dist`
- `superadmin.bookflow.example.com` 指向 `frontend/bookflow_superadmin/dist`
- `/api/*` 代理到后端并去掉 `/api` 前缀
- `/uploads/*` 代理到后端上传文件目录

正式对外运行时应使用 HTTPS，可以在 nginx 配好域名后用 certbot 签发证书。

## 5. 线上检查

```bash
curl https://reader.bookflow.example.com/api/health
curl https://admin.bookflow.example.com/api/health
curl https://superadmin.bookflow.example.com/api/health
```

如果这些检查返回 `status: ok`，前端静态文件、反向代理和后端健康接口已经连通。

## 6. 数据库说明

当前默认数据库是 SQLite，适合演示、单机内测和低并发部署。正式多用户生产环境建议迁移到 PostgreSQL 或 MySQL，并补充迁移、备份和恢复流程。
