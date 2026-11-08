# 寻味港 Restaurant Discovery and Recommendation Platform

本项目是 DSC5003 的餐厅发现与推荐应用，使用 **Vue 3 + FastAPI + PostgreSQL**。用户可以注册登录、搜索和筛选餐厅、查看详情、收藏、发布评分与评论、设置菜系偏好，并获得推荐。

本文面向首次从 GitHub 下载项目的使用者。推荐运行方式是：**启动 PostgreSQL，然后在两个终端中分别启动后端和前端**。不需要使用原开发者的数据库或账号，仓库中的 SQL 和 CSV 可用于建立自己的本地数据库。

## 1 项目结构

```text
.
├── README.md
├── backend/
│   ├── requirements.txt          # Python 依赖
│   ├── run.py                    # 后端启动入口，端口 8000
│   ├── app/
│   │   ├── main.py               # FastAPI 应用与路由注册
│   │   ├── auth.py               # 密码哈希与 JWT 验证
│   │   ├── db_config.py          # PostgreSQL 连接配置
│   │   ├── routers/              # 登录、餐厅、收藏、评论、偏好等 API
│   │   ├── schemas/              # 请求数据验证
│   │   └── database/             # 接口、数据库工厂及 PostgreSQL 查询与推荐
│   └── tests/
│       └── test_postgres_integration.py
├── frontend/
│   ├── package.json
│   ├── package-lock.json         # 固定前端依赖版本
│   ├── vite.config.js            # 将 /api 请求代理到后端 8000 端口
│   ├── index.html
│   └── src/
│       ├── main.js              # 前端入口
│       ├── App.js
│       ├── views/               # 首页、搜索、详情、登录、收藏、偏好等页面
│       ├── components/          # 公共组件
│       ├── router/              # 页面路由与登录检查
│       ├── api/                 # Axios 请求封装
│       ├── stores/              # 用户登录状态
│       └── assets/              # 样式与图标
├── database/
│   ├── schema_postgresql.sql    # 新数据库的完整建表脚本
│   ├── import_data.py           # 导入 CSV 并重算餐厅评分
│   ├── migrate_review_details.py# 已有旧数据库的评论字段升级
│   ├── recalculate_ratings.py   # 重算已有数据库中的评分
│   └── migrations/             # SQL 升级与评分维护脚本
├── data/output/                # 数据库初始化所需 CSV
└── report/                     # 报告与项目核对材料，不参与运行
```

前端使用 JavaScript Vue 组件（`App.js`、`views/*.js`），不是 `.vue` 单文件组件。推荐逻辑在 `backend/app/database/postgres_repo.py` 中实现，不需要额外启动推荐服务。

请求流程：浏览器 → Vue 前端 → `/api` → FastAPI → PostgreSQL → JSON → 页面。

## 2 环境准备

请先安装以下软件，并确认可以在终端运行对应命令：

|软件|建议环境|检查命令|
|---|---|---|
|Python|3.11–3.13，当前项目曾使用 3.13 运行|`python3 --version`（Windows 用 `py --version`）|
|Node.js 与 npm|建议 Node.js 22 LTS|`node --version`、`npm --version`|
|PostgreSQL|建议 15 或更新版本，包含 psql 客户端|`psql --version`|
|Git|可选，也可直接下载 ZIP|`git --version`|

macOS 可以使用 Postgres.app；Windows 可以使用 PostgreSQL 安装程序。安装后启动数据库服务，并记下自己机器上的**数据库用户名、密码和端口**。这些信息由你本机的安装决定，不是 GitHub 账号，也不是本项目网页的登录账号。

首次安装依赖需要联网。前端的 Google Fonts 加载也需要网络，但字体加载失败时可使用浏览器备用字体。

## 3 下载代码

在 GitHub 仓库页面点击 **Code → Download ZIP**，解压后进入含有本 README 的文件夹；也可以复制仓库的实际 HTTPS 地址，使用 `git clone` 下载。

以下命令中的“项目根目录”指同时包含 `backend`、`frontend`、`database` 和 `data` 的目录。请替换示例路径，不要使用原开发者电脑的绝对路径。

```bash
cd /你的路径/restaurant-platform
```

Windows PowerShell 示例：

```powershell
cd C:\你的路径\restaurant-platform
```

## 4 首次安装后端依赖

在项目根目录执行。

macOS / Linux：

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt
```

Windows PowerShell：

```powershell
py -m venv backend/.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
```

如果 PowerShell 不允许执行激活脚本，可以不激活，直接使用虚拟环境中的 Python，例如：

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

后面的 `python` 命令也可替换为对应的虚拟环境解释器。不要上传或复制其他电脑的 `.venv`，应在自己的电脑重新创建。

## 5 配置数据库连接

在安装好后端依赖的同一个终端中设置变量。以下示例假定 PostgreSQL 在本机 5432 端口运行，用户名为 `postgres`；如果实际不同，请修改。

macOS / Linux：

```bash
export PGHOST=localhost
export PGPORT=5432
export PGDATABASE=restaurant5003
export PGUSER=postgres
```

Windows PowerShell：

```powershell
$env:PGHOST = 'localhost'
$env:PGPORT = '5432'
$env:PGDATABASE = 'restaurant5003'
$env:PGUSER = 'postgres'
```

**只有数据库配置了密码时才设置密码变量**，将示例文字换成自己的数据库密码：

```bash
# macOS / Linux
export PGPASSWORD='你的数据库密码'
```

```powershell
# Windows PowerShell
$env:PGPASSWORD = '你的数据库密码'
```

如果本机允许无密码连接，可以不设置 `PGPASSWORD`。如果之前设置过错误值，可用 `unset PGPASSWORD`（macOS / Linux）或 `Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue`（PowerShell）移除。

注意：

- 环境变量只影响当前终端及其启动的进程。关闭终端后，下次需重新设置。
- 项目**不会自动读取 `.env` 文件**，仅创建 `.env` 不会生效。
- 也支持 `DATABASE_URL`，并且它优先于上述 `PG*` 变量。若修改 `PG*` 后连接仍指向旧库，请检查是否设置了 `DATABASE_URL`。
- `JWT_SECRET` 是应用签名密钥，与数据库密码无关。本地单进程运行可不设置，此时每次重启后端会生成新密钥，需要重新登录。需要重启后保持登录或使用多个进程时，请设置并保存自己的随机长密钥，勿提交真实密钥。

## 6 首次创建数据库并导入数据

先确认 PostgreSQL 已启动，且当前终端仍处于项目根目录，已配置上一节的环境变量。

下面步骤**仅用于首次建立新的空数据库**。已有本项目数据时请跳到第 7 节，不要重复建表或导入。

```bash
psql -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE restaurant5003 ENCODING 'UTF8';"
psql -d restaurant5003 -v ON_ERROR_STOP=1 -f database/schema_postgresql.sql
python database/import_data.py
```

这三条命令适用于 macOS / Linux 和 Windows PowerShell（Python 环境已激活）。如果你选用了其他数据库名，请同时修改 `PGDATABASE` 和命令中的 `restaurant5003`。账号需要有建库权限；否则请通过 pgAdmin 或数据库管理员预先创建空库。

导入脚本读取仓库中的 `data/output/*.csv`，按外键顺序导入并重算餐厅评分。成功时会输出各表行数及“全部导入完成”。导入失败会整体回滚本次导入，但之前执行的建表操作仍保留；修正错误后可对仍为空的表重试导入。

可检查是否已有餐厅数据：

```bash
psql -d restaurant5003 -c "SELECT COUNT(*) AS restaurant_count FROM restaurant;"
```

`user_cuisine_score.csv` 是辅助数据，不单独导入；初始化实际使用 `user_preference.csv`。收藏表和菜单表初始为空是预期情况。

## 7 启动项目

### 终端 1 启动后端

确认 PostgreSQL 正在运行。在项目根目录激活虚拟环境，并按照第 5 节设置数据库连接变量，再执行：

```bash
cd backend
python run.py
```

Windows 未激活虚拟环境时，在项目根目录可直接执行：

```powershell
cd backend
.\.venv\Scripts\python.exe run.py
```

看到 `Uvicorn running on http://0.0.0.0:8000` 表示后端已启动。浏览器访问：

- 健康检查：[http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)，应返回 `{"status":"ok","database":"postgresql"}`。
- API 文档：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)。

### 终端 2 安装并启动前端

另外打开一个终端，进入项目的 `frontend` 目录：

```bash
cd /你的路径/restaurant-platform/frontend
npm ci
npm run dev
```

Windows 请将 `cd` 路径替换为自己的 Windows 路径。`npm ci` 按仓库的锁文件安装依赖，首次下载或依赖更新后执行即可；平时只需 `npm run dev`。

打开终端显示的 **Local** 地址，通常是 [http://localhost:5173](http://localhost:5173)。如果端口被占用，Vite 可能使用其他端口，以终端输出为准。

前端通过 Vite 将 `/api` 代理到 `http://127.0.0.1:8000`，因此两个终端都必须保持运行。分别按 `Ctrl + C` 停止服务。

### 日常启动顺序

1. 启动 PostgreSQL。
2. 终端 1 激活 Python 虚拟环境、设置数据库变量，进入 `backend` 执行 `python run.py`。
3. 终端 2 进入 `frontend`，执行 `npm run dev`。
4. 打开前端终端显示的地址。无需重新建表、导入 CSV 或安装依赖。

### 可选的免 npm 方式

后端启动后也可直接打开 [http://127.0.0.1:8000](http://127.0.0.1:8000)。这个入口通过 `esm.sh` CDN 加载 Vue 等依赖，电脑必须能访问该 CDN。课程演示建议使用上面的前后端分开启动方式。

## 8 首次使用与功能检查

请在页面中**注册一个新账号**，再进行登录测试。CSV 中导入用户的 PIN 不是应用的密码哈希，不能直接使用这些用户登录。

建议依次检查：

1. 首页能显示餐厅及推荐。
2. 搜索餐厅，并按地区、菜系或餐厅类型筛选；切换排序。
3. 打开详情，查看评分与评论。
4. 注册登录后收藏餐厅，在收藏页确认结果。
5. 发布评分和评论，可填写人均消费与推荐菜。
6. 设置菜系偏好，再回首页查看推荐。

数据局限：源数据没有餐厅价格，因此价格筛选禁用、价格不参与推荐；菜单表没有初始数据；餐厅子类部分属性为空时显示未知。推荐目前不使用浏览历史。这些情况不代表数据库导入失败。

## 9 测试和构建

在**项目根目录**、已激活后端虚拟环境并设置数据库连接变量的终端执行：

```bash
python backend/tests/test_postgres_integration.py
```

测试会在指定数据库内创建独立随机 schema、导入 CSV，并验证搜索、类型筛选、注册、收藏幂等性、评论、偏好回滚与推荐，最后删除临时 schema。账号需要 `CREATE SCHEMA` 权限；测试不修改应用的现有表。成功时输出以 `PASS:` 开头的结果。

检查前端能否打包：

```bash
cd frontend
npm run build
```

构建产物生成于 `frontend/dist/`。本 README 的运行方式仍是 `npm run dev`；当前 FastAPI 入口服务的是源文件，不会自动切换为 `dist`。如需正式部署，应另外配置静态文件服务和 API 转发。

## 10 已有旧数据库升级

仅适用于已有旧版数据库、希望保留现有数据的使用者。首次按当前 schema 建库的人无需执行本节。

在项目根目录，激活虚拟环境并设置数据库变量后运行：

```bash
python database/migrate_review_details.py
python database/recalculate_ratings.py
```

第一条补充评论的人均消费和推荐菜字段，可重复运行；第二条依据全部评论重算餐厅存储评分。不要通过再次运行完整建表脚本升级旧库。

## 11 常见问题

|现象|检查与处理|
|---|---|
|`psql: command not found` 或无法识别 psql|将 PostgreSQL 的 `bin` 目录加入 PATH，或使用 psql 的完整路径；Postgres.app 的客户端通常位于其安装目录的 `Contents/Versions/latest/bin`|
|数据库 `Connection refused`|启动 PostgreSQL，确认服务端口与 `PGPORT` 一致|
|`password authentication failed` / `no password supplied`|核对本机数据库用户名和密码，正确设置 `PGUSER`、`PGPASSWORD`|
|`role ... does not exist`|本机数据库没有该角色，将 `PGUSER` 改为安装时创建的实际角色|
|`database ... does not exist`|先按第 6 节创建数据库，核对 `PGDATABASE`|
|`relation ... does not exist`|尚未建表，或连接到了错误数据库|
|`relation ... already exists` / 重复主键|可能重复初始化；已有完整数据直接启动，不要再次导入|
|`ModuleNotFoundError`|确认已使用 backend 虚拟环境，并安装 requirements 中的依赖|
|前端出现 Network Error、代理错误|后端必须已在 8000 端口运行；核对前端代理配置|
|页面空白，使用的是 8000 地址|检查 CDN 网络，或改用 `npm ci`、`npm run dev` 后访问 Vite 地址|
|`review.spend_per_person` 不存在|已有数据库缺少升级，执行第 10 节迁移|
|登录突然失效|未配置固定 JWT_SECRET 时，重启后端会使旧令牌失效，重新登录即可|
|8000 端口被占用|停止之前的后端进程；若修改后端端口，也要修改 `frontend/vite.config.js` 的代理目标|

排查时优先查看**后端终端的具体报错**，然后查看前端终端和浏览器开发者工具的 Network 面板。

## 12 推荐逻辑说明

所有候选餐厅先在 SQL 中计算分数，再排序取 Top K；搜索在排序后分页。

```text
搜索排序分 = 0.80 × 可信评分 + 0.20 × 热度
推荐分     = 0.50 × 菜系匹配 + 0.50 × 搜索排序分
```

- 菜系匹配：用户对该餐厅菜系的最大偏好分 / 5，无偏好为 0。
- 可信评分：`(评论数 × 真实均分 + 20 × 3.5) / (评论数 + 20) / 5`；无评论为 0。页面显示真实均分，可信评分仅用于排序。
- 热度：`min(1, ln(1 + 评论数 + 收藏数) / ln(101))`。
- 未登录或无偏好的用户按评分和热度推荐。
- 手动偏好会替换当前选择，选中的菜系记为 5 分。收藏增加 0.2；评论按 5、4、3、2、1 星分别调整 +0.3、+0.1、0、−0.1、−0.3，限制在 0–5。没有该菜系偏好时以 1 分为基准；重复收藏不加分，取消收藏不扣分。
- 导入偏好初值来自历史平均评分，后续是兴趣分，不再代表平均评分。列表、详情与推荐实时聚合 review 中的评分。

## 13 仓库文件说明

运行所需内容包括后端与前端源码、Python 依赖文件、前端依赖及锁文件、数据库 SQL 与脚本，以及 `data/output/` 下的 CSV。不能只上传前后端源码而遗漏初始化数据。

`.gitignore` 已排除 `.venv/`、`node_modules/`、`frontend/dist/`、Python 缓存、`.DS_Store` 和 `.env`。请勿提交本机密码或真实签名密钥；下载者应按本文自行创建环境和数据库。
