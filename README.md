# AI智能瞭望与智能问数系统

## 1. 项目概述
本项目是一个基于 B/S 架构的 Web 应用程序，采用 Tornado MVC 组织代码，目标是构建“AI智能瞭望与智能问数系统”。当前已具备较完整的后台管理能力（RBAC 权限、模型引擎、瞭望采集与数据仓库等），并提供若干独立业务页面用于采集与测试。

## 2. 技术栈
- **后端语言**: Python 3.11
- **Web 框架**: Tornado 6.5.5
- **数据库**: SQLite3
- **前端技术**: HTML5 + CSS3 + JavaScript
- **前端UI库与组件** (已本地化部署于 `app/static/dist/` 目录):
  - Layui 2.13.6
  - Bootstrap 5.3.8
  - FontAwesome 5.15.4

## 3. 架构设计 (MVC 架构)
本项目采用了经典的 MVC（Model-View-Controller）设计模式：
- **Model (模型层)**: 负责数据访问与业务逻辑。使用 `sqlite3` 与数据库交互，通过实体类（如 `UserRepository`）封装数据操作。
- **View (视图层)**: 负责用户界面的呈现。使用 Tornado 原生的模板引擎，结合 HTML/CSS/JS 渲染页面（如 `base.html`, `login.html`, `index.html`）。
- **Controller (控制层)**: 负责接收 HTTP 请求、处理业务流程，并协调 Model 和 View。在 Tornado 中，以 `RequestHandler` 的形式存在（如 `LoginHandler`, `IndexHandler`）。

## 4. 目录结构说明
```text
cnAgentOS/
├── app.md                  # 原有目录结构说明文档
├── app.py                  # 项目主入口，Tornado Web 容器及路由配置
├── test.py                 # 单元测试与临时测试脚本，包含数据库初始化和用户测试
├── app/                    # 核心应用程序包
│   ├── __init__.py         # 标识 app 为 Python 包
│   ├── controllers/        # 控制层 (Controller)
│   │   ├── __init__.py     # 标识 controllers 为 Python 包
│   │   ├── auth.py         # 认证相关路由 (登录、退出)
│   │   ├── base.py         # 基础 RequestHandler，提供公共方法（如 get_current_user）
│   │   ├── home.py         # 后台首页/控制台（动态菜单渲染）
│   │   ├── user.py         # 用户管理（CRUD/分页/角色绑定）
│   │   ├── role.py         # 角色管理（CRUD/超管保护）
│   │   ├── menu.py         # 功能菜单管理（树形CRUD）
│   │   ├── model_engine.py # 模型引擎（CRUD/默认模型/Token统计/测试对话SSE）
│   │   ├── spy_source.py   # 瞭望采集源管理（CRUD/启用列表）
│   │   ├── spy.py          # 瞭望采集（SSE日志+候选数据推送+手动入库）
│   │   └── data_warehouse.py # 数据仓库（列表/删除/批删）
│   ├── models/             # 模型层 (Model)
│   │   ├── __init__.py     # 标识 models 为 Python 包
│   │   ├── db.py           # 数据库连接池与初始化建表脚本
│   │   ├── user.py         # 用户与用户-角色映射
│   │   ├── role.py         # 角色与角色-菜单映射
│   │   ├── menu.py         # 菜单树构建与按角色过滤
│   │   ├── model_engine.py # 模型服务与Token统计
│   │   ├── spy_source.py   # 采集源管理
│   │   └── data_warehouse.py # 数据仓库（含 upsert_batch）
│   ├── static/             # 静态资源 (View 辅助)
│   │   ├── css/base.css    # 基础样式表
│   │   └── js/base.js      # 基础脚本
│   └── templates/          # 模板文件 (View)
│       ├── base.html       # 基础母版页面
│       ├── index.html      # 后台首页模板
│       ├── login.html      # 登录页面模板
│       ├── dashboard.html  # 控制台占位页
│       ├── register.html   # 注册页面模板 (待开发)
│       ├── user/list.html  # 用户管理页
│       ├── role/list.html  # 角色管理页
│       ├── menu/list.html  # 功能菜单管理页
│       ├── model_engine/list.html # 模型引擎页
│       ├── spy/source_list.html   # 瞭望数据源管理页
│       ├── spy/spy.html           # 瞭望采集页（独立搜索风格）
│       └── data_warehouse/list.html # 数据仓库列表页
├── database/               # 数据库文件存放目录
│   └── app.db              # SQLite 数据库文件 (由程序自动生成)
└── venv/                   # Python 虚拟环境目录
```

## 5. 已实现功能
当前系统已完成以下核心功能：
1. **服务启动与配置**: 通过 `app.py` 启动 Tornado 服务，配置模板/静态资源路径、安全 Cookie（`cookie_secret`）以及 CSRF 防护（`xsrf_cookies`）。
2. **数据库初始化与轻量迁移**: 启动时调用 `init_db()` 自动建表，并对历史库做兼容（例如为 `spy_data` 补列、建立唯一索引）。
3. **登录态与认证**:
   - 安全 Cookie 会话管理（`set_secure_cookie`）。
   - `BaseHandler.get_current_user()` 提供统一登录态获取；`@tornado.web.authenticated` 保护页面与接口。
   - 密码存储采用 PBKDF2-HMAC-SHA256 加盐哈希。
4. **RBAC 权限体系（管理侧）**:
   - 用户/角色/菜单功能管理（CRUD + 分页/树形）。
   - 角色与菜单授权（二级联动映射）。
   - 根据用户角色动态过滤并渲染后台左侧菜单树（超级管理员默认全量菜单）。
5. **模型引擎（管理侧）**:
   - 模型服务配置 CRUD（OpenAI 范式：`model_name/api_key/base_url`）。
   - 设置默认模型、Token 统计展示。
   - 测试对话支持 SSE 流式响应。
6. **智能瞭望与数据仓库（管理侧 + 独立采集页）**:
   - 瞭望数据源管理（动态配置 URL 模板与请求 headers，启用/停用）。
   - 采集过程 SSE 日志输出；采集结果以橱窗列表展示（不自动入库）。
   - 支持批量勾选后手动入库到数据仓库（upsert：存在则更新，不存在则新增）。
   - 数据仓库列表分页、单删/批删。

## 6. 主要路由
- 认证：`/auth/login`、`/auth/logout`
- 管理侧：`/`（后台框架）、`/dashboard`
- 用户/角色/菜单：`/user/list`、`/role/list`、`/menu/list`（对应 API：`/api/user`、`/api/role`、`/api/menu`）
- 模型引擎：`/model_engine/list`（API：`/api/model_engine`、`/api/model_engine/test`）
- 瞭望管理：`/spy_source/list`（API：`/api/spy_source`）、`/spy`（API：`/api/spy/run`、`/api/spy/commit`）
- 数据仓库：`/data_warehouse/list`（API：`/api/data_warehouse`）

## 7. 数据库设计（SQLite）
核心表（由 `app/models/db.py:init_db()` 创建/维护）：
- `users`：用户基础信息
- `roles`：角色
- `menus`：菜单/功能
- `user_roles`：用户-角色映射
- `role_menus`：角色-菜单映射
- `ai_models`：模型服务配置（含 `is_default`、`total_tokens`）
- `spy_sources`：瞭望采集源
- `spy_data`：数据仓库（包含 `update_at`；并对 `(source_id,url)` 建立唯一索引用于去重与 upsert）

## 8. 后续开发指南
在后续开发“AI智能瞭望与智能问数系统”时，请遵循以下规范：
1. **新增业务路由**: 
   - 在 `app/controllers/` 目录下创建新的 `.py` 文件，继承 `app.controllers.base.BaseHandler`。
   - 如果接口需要登录权限，请在请求方法（如 `get`, `post`）上添加 `@tornado.web.authenticated` 装饰器。
   - 编写完成后，务必在根目录的 `app.py` 中的 `make_app()` 路由列表里注册新路由。
2. **新增数据模型**:
   - 在 `app/models/` 目录下创建新的业务模型文件。
   - 涉及建表操作的，请在 `app/models/db.py` 的 `init_db()` 方法中追加相应的 `CREATE TABLE IF NOT EXISTS` 语句。
   - 尽量将数据库的 CRUD 操作封装在 `XxxRepository` 静态方法中。
3. **前端页面开发**:
   - HTML 文件放在 `app/templates/` 下，建议继承 `base.html` 保持页面结构统一。
   - 表单提交时，务必在 `<form>` 标签内包含 `{% module xsrf_form_html() %}` 以通过 CSRF 校验。
   - 静态资源（CSS, JS, 图片等）存放在 `app/static/` 目录下，在模板中通过 `{{ static_url('...') }}` 引用。
   - 页面自定义样式请放在 `{% block style %}` 中（由 `base.html` 在 head 内输出），避免样式丢失。
4. **测试规范**:
   - 可以继续在 `test.py` 中编写临时的功能测试代码。
