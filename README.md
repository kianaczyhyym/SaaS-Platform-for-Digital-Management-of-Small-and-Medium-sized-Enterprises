# SaaS Platform 实训项目

面向中小企业数字化管理的前后端分离实训项目，包含库存、客户和财务等页面。前端采用 Vue 3 + Vite，后端采用 Django REST Framework，数据库使用 MySQL。

## 环境要求

- Windows 10/11
- Python 3.13（本文重建示例使用 Python 3.13.14）
- Node.js 20.19+ 或 22.12+，并安装 npm
- MySQL Server，且 MySQL 服务已启动

## 首次配置

### 1. 配置 MySQL

在 MySQL 中创建项目数据库：

```sql
CREATE DATABASE saas_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

后端数据库连接参数在 `backend/backend/settings.py` 的 `DATABASES` 中。每位部署者都要按自己的 MySQL 环境修改以下配置：

```python
'NAME': 'saas_db',       # 数据库名；需要先在 MySQL 中创建
'USER': 'MySQL用户名',   # 该 MySQL 实例的用户名
'PASSWORD': 'MySQL密码', # 对应用户的密码
'HOST': '127.0.0.1',     # MySQL 所在电脑；远程数据库时改成其 IP/域名
'PORT': '3306',          # MySQL 端口
```

请勿把真实数据库密码提交到公开仓库。首次运行前还要在 `settings.py` 中将 `SECRET_KEY` 的占位内容替换为部署者自己生成的随机密钥；每个部署环境都应使用独立密钥，不要沿用仓库里的示例值。

### 2. 重建后端虚拟环境

在 CMD 中进入项目的 `backend` 目录。以下命令展示了使用 Python 3.13 重建虚拟环境的过程：

```bat
py -3.13 -m venv venv
venv\Scripts\python --version
venv\Scripts\python -m pip install --upgrade pip
```

确认 `backend\venv\Scripts\python --version` 输出 Python 3.13.x。安装项目根目录 `requirements.txt` 中的通用依赖：

```bat
venv\Scripts\python -m pip install -r ..\requirements.txt
```

本项目后端还需要 Django 及相关依赖，继续安装：

```bat
venv\Scripts\python -m pip install "Django==6.1.3" djangorestframework django-cors-headers PyMySQL djangorestframework-simplejwt
```

> 根目录 `requirements.txt` 是原项目的通用 Python 依赖列表，不包含 Django 后端所需的全部依赖，因此需要执行上面第二条安装命令。

### 3. 检查并启动后端

仍在 `backend` 目录运行：

```bat
venv\Scripts\python manage.py check
venv\Scripts\python manage.py migrate --check
venv\Scripts\python manage.py migrate
venv\Scripts\python manage.py runserver 0.0.0.0:8000
```

`migrate --check` 用于检查是否有未生成的迁移；首次创建数据库或需要同步数据库结构时，还要运行 `migrate`。后端默认端口为 8000。保持此 CMD 窗口运行。

本机后端地址：<http://127.0.0.1:8000/>。项目没有为根路径 `/` 配置网页，因此打开该地址显示 Django 404 属正常现象；API 地址以 `/api/` 开头。

### 4. 创建后台超级用户并打开管理页面

首次初始化数据库后，在 `backend` 目录运行：

```bat
venv\Scripts\python manage.py createsuperuser
```

按提示输入用户名、邮箱（可选）和密码。确保 Django 后端正在运行，然后在浏览器打开：

```text
http://127.0.0.1:8000/admin/
```

使用刚创建的超级用户登录。Django 管理页面用于管理用户账号和已注册的后台数据模型；删除用户会移除该账号，删除业务记录会影响对应数据。它不能用来删除 MySQL 登录凭据、修改部署配置或清除 GitHub 提交历史。操作数据前请确认删除范围，必要时先备份数据库。

### 5. 安装并启动前端

新开一个 CMD 窗口，进入 `frontend` 目录：

```bat
npm ci
npm run dev
```

浏览器访问 <http://localhost:5173/>。使用系统已有的 `node_modules` 时可以直接运行 `npm run dev`；新电脑或依赖目录缺失时先运行 `npm ci`。

## 更换电脑或局域网地址时修改 API 代理

前端通过 Vite 代理把 `/api` 请求转发给 Django。打开 `frontend/vite.config.js`，修改 `server.proxy['/api'].target`：

```js
target: 'http://127.0.0.1:8000', // 转发到 Django
```

如果前后端都运行在同一台电脑，使用 `127.0.0.1` 即可。**把项目部署到另一台电脑时**，按实际网络和部署方式修改这个地址：

- Django 与 Vite 在同一台电脑：仍可使用 `http://127.0.0.1:8000`。
- Django 在另一台电脑：将 `127.0.0.1` 改为运行 Django 的电脑 IP 或域名，例如 `http://192.168.1.20:8000`，并确保网络、防火墙和 Django 监听地址允许访问。

保存 `vite.config.js` 后重启 Vite（在前端终端按 `Ctrl+C` 停止，再运行 `npm run dev`）。局域网访问前端时，手机和电脑应连接同一网络；手机打开 `http://运行 Vite 的电脑IP:5173/`。

## 常见问题

- **`No module named 'django'`**：当前 Python 环境没有 Django。使用 `backend\venv\Scripts\python` 执行命令，并按上文安装 Django 依赖。
- **Vite API 代理超时或连接失败**：确认 Django 正在运行，并核对 `frontend/vite.config.js` 中的 `target` 地址和端口。
- **数据库连接失败**：确认 MySQL 服务已启动，`saas_db` 已创建，并检查 `settings.py` 中数据库连接配置。
- **前端 API 返回 401**：先通过应用登录；业务 API 需要登录令牌。

