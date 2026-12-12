# SaaS Platform (综合实战项目)

这是一个前后端分离的 SaaS 平台项目，包含基于 Django 的后端 API 服务和基于 Vue 3 + Vite 的前端界面。项目使用现代的依赖管理工具，确保开发环境的一致性和可移植性。

## 🛠️ 技术栈

**后端 (Backend):**
*   Python 3.13+
*   Django & Django REST Framework (DRF)
*   MySQL (使用 `pymysql` 驱动)
*   依赖与环境管理: `uv` (极速 Python 包管理器)
*   认证机制: JWT (`djangorestframework-simplejwt`)

**前端 (Frontend):**
*   Vue 3
*   Vite (构建工具)
*   Node.js & `npm`

---

## 📂 项目结构

```text
saas-platform/
├── backend/            # Django 后端代码
│   ├── manage.py
│   ├── pyproject.toml  # 后端依赖配置 (uv)
│   └── .env.example    # 环境变量模板
├── frontend/           # Vue 前端代码
│   ├── package.json    # 前端依赖配置 (npm)
│   └── vite.config.js
├── .gitignore
└── README.md
```
---

## 🚀 快速启动指南 (给克隆此项目的开发者)

### 0. 环境准备
请确保你的电脑上已经安装了以下工具：
*   [Python 3.13+](https://www.python.org/)
*   [uv](https://github.com/astral-sh/uv) (用于管理 Python 环境)
*   [Node.js](https://nodejs.org/) (建议 LTS 版本)
*   [MySQL](https://www.mysql.com/) (确保本地 MySQL 服务已启动)

### 1. 配置 MySQL

在 MySQL 中创建项目数据库：
建库sql代码见根目录sql文件


### 2. 后端启动 (Django)
进入后端目录：
```bash
cd backend
```

**第一步：同步虚拟环境**
无需手动创建虚拟环境和激活，直接运行：
```bash
uv sync
```

**第二步：配置环境变量**
复制环境变量模板文件，并重命名为 `.env`：
*   Windows: `copy .env.example .env`
*   Mac/Linux: `cp .env.example .env`

打开新建的 `.env` 文件，填入你本地真实的 MySQL 数据库配置和 Django 密钥：
```env
db_name=your_database_name
db_user=root
db_password=your_password
SECRET_KEY=your_secret_key
```

**第三步：初始化数据库**
生成并应用数据库迁移文件：
```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
```

**第四步：启动后端服务**
```bash
uv run python manage.py runserver
```
后端服务将运行在 `http://127.0.0.1:8000/`


### 2. 前端启动 (Vue)
**另开一个终端窗口**，进入前端目录：
```bash
cd frontend
```

**第一步：安装依赖**
```bash
npm install
```
*(国内网络如果缓慢，可先执行 `npm config set registry https://registry.npmmirror.com`)*

**第二步：启动前端开发服务器**
```bash
npm run dev
```
前端页面将运行在 `http://localhost:5173/`（具体端口以终端输出为准）。

---


### 3. 创建后台超级用户并打开管理页面

首次初始化数据库后，在 `backend` 目录运行：

```bat
venv\Scripts\python manage.py createsuperuser
```

按提示输入用户名、邮箱（可选）和密码。确保 Django 后端正在运行，然后在浏览器打开：

```text
http://127.0.0.1:8000/admin/
```

使用刚创建的超级用户登录。Django 管理页面用于管理用户账号和已注册的后台数据模型；删除用户会移除该账号，删除业务记录会影响对应数据。


## 更换电脑或局域网地址时修改 API 代理

前端通过 Vite 代理把 `/api` 请求转发给 Django。打开 `frontend/vite.config.js`，可修改 `server.proxy['/api'].target`：

```js
target: 'http://127.0.0.1:8000', // 转发到 Django
```

如果前后端都运行在同一台电脑，使用 `127.0.0.1` 即可。**把项目部署到另一台电脑时**，按实际网络和部署方式修改这个地址：

- Django 与 Vite 在同一台电脑：仍可使用 `http://127.0.0.1:8000`。
- Django 在另一台电脑：将 `127.0.0.1` 改为运行 Django 的电脑 IP 或域名，例如 `http://192.168.1.20:8000`，并确保网络、防火墙和 Django 监听地址允许访问。

保存 `vite.config.js` 后重启 Vite（在前端终端按 `Ctrl+C` 停止，再运行 `npm run dev`）。局域网访问前端时，手机和电脑应连接同一网络；手机打开 `http://运行 Vite 的电脑IP:5173/`。

## 常见问题

- **Vite API 代理超时或连接失败**：确认 Django 正在运行，并核对 `frontend/vite.config.js` 中的 `target` 地址和端口。
- **数据库连接失败**：确认 MySQL 服务已启动，数据库已创建，并检查 .env 中数据库连接配置。
- **前端 API 返回 401**：先通过应用登录；业务 API 需要登录令牌。

