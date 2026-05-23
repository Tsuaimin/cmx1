# AI智能瞭望与智能问数系统

## 1. 项目概述
本项目是一个基于 B/S 架构的 Web 应用程序，旨在构建“AI智能瞭望与智能问数系统”。当前项目已经完成了基础的框架搭建以及核心的登录验证功能，为后续的业务开发奠定了坚实的基础。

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
│   │   └── home.py         # 后台首页路由
│   ├── models/             # 模型层 (Model)
│   │   ├── __init__.py     # 标识 models 为 Python 包
│   │   ├── db.py           # 数据库连接池与初始化建表脚本
│   │   └── user.py         # 用户业务对象，提供创建用户、验证密码等方法
│   ├── static/             # 静态资源 (View 辅助)
│   │   ├── css/base.css    # 基础样式表
│   │   └── js/base.js      # 基础脚本
│   └── templates/          # 模板文件 (View)
│       ├── base.html       # 基础母版页面
│       ├── index.html      # 后台首页模板
│       ├── login.html      # 登录页面模板
│       └── register.html   # 注册页面模板 (待开发)
├── database/               # 数据库文件存放目录
│   └── app.db              # SQLite 数据库文件 (由程序自动生成)
└── venv/                   # Python 虚拟环境目录
```

## 5. 已实现功能
当前系统已完成以下基础核心功能：
1. **服务启动与配置**: 通过 `app.py` 启动 Tornado 服务，配置了模板路径、静态文件路径、安全 Cookie 密钥（`cookie_secret`）以及跨域伪造请求保护（`xsrf_cookies`）。
2. **数据库初始化**: 启动服务时会自动调用 `init_db()` 检查并创建基础数据库表。
3. **安全认证体系**:
   - 实现了基于安全 Cookie (`set_secure_cookie`) 的用户会话管理。
   - 提取了 `BaseHandler` 并重写 `get_current_user` 方法，为所有需要权限校验的接口提供统一拦截。
   - 密码存储采用了 `PBKDF2-HMAC-SHA256` 算法进行加盐（Salt）加密存储，保证了数据安全性。
4. **用户登录功能 (`/auth/login`)**:
   - 支持 GET 请求渲染登录页面。
   - 支持 POST 请求验证账号密码，错误时保留表单并提示错误信息，成功则建立会话并跳转至首页。
5. **用户退出功能 (`/auth/logout`)**: 清除用户 Cookie 并重定向到登录页。
6. **受保护的后台首页 (`/`)**: 使用 `@tornado.web.authenticated` 装饰器，必须登录后才能访问。

## 6. 数据库设计
当前已创建核心用户表 `users`：
- `id`: 主键，自增。
- `username`: 用户名，唯一，不可为空。
- `password_hash`: 加密后的密码哈希值。
- `salt`: 密码加密所用的随机盐值。
- `create_at`: 记录创建时间，默认为当前时间。

## 7. 后续开发指南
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
4. **测试规范**:
   - 可以继续在 `test.py` 中编写临时的功能测试代码。
