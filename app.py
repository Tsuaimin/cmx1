# 程序的主入口
# 承担服务器容器+程序作用
# 服务器容器：提供http容器服务，程序放置于该容器中运行
# 程序：本体-智能瞭望与智能问数系统 B/s架构
import os
import tornado.ioloop
import tornado.web
from tornado.httpserver import HTTPServer

# from app.controllers.base import BaseHandler
# 引入auth - controller层
from app.controllers.auth import LoginHandler,LogoutHandler
from app.controllers.home import IndexHandler, DashboardHandler
from app.controllers.user import UserPageHandler, UserApiHandler
from app.controllers.menu import MenuPageHandler, MenuApiHandler
from app.controllers.role import RolePageHandler, RoleApiHandler
# 引入db - model层
from app.models.db import init_db, get_connection
from app.models.user import UserRepository
from app.models.role import RoleRepository
from app.models.menu import MenuRepository

# class HealthHandler(tornado.web.RequestHandler):
# 	def get(self):
# 		self.write({"status":"ok"})

# class LoginHandler(tornado.web.RequestHandler):
# 	def get(self):
# 		self.write(f"""<h3>模拟登录验证测试BaesHandler</h3>

# 			<form method="post">

			
# 			<button type="submit">登录admin</button>
# 			"""
# 			+  self.xsrf_form_html() +
# 			"""
# 			</form>
# 			""")

# 	def post(self):
# 		next_url = self.get_argument("next","/private")
# 		self.set_secure_cookie("username","admin")
# 		# 写完安全的cookie以后，跳转到目标地址
# 		self.redirect(next_url)


# class PrivateHandler(BaseHandler):
# 	@tornado.web.authenticated
# 	def get(self):
# 		self.write(self.current_user)


def make_app():
	# return tornado.web.Application([
	# 	("/abc",HealthHandler),
	# 	("/login.jsp",HealthHandler),
	# 	("/",HealthHandler),
	# 	("/login.php",HealthHandler)
	# ],debug=True)
	# return tornado.web.Application([
	# 		(r"/",LoginHandler),
	# 		(r"/login",LoginHandler),
	# 		(r"/abc",HealthHandler),
	# 		(r"/private",PrivateHandler)
	# 	],
	# 	cookie_secret="demo-cookie-secret-change-me",
	# 	login_url="/",
	# 	xsrf_cookies=True,
	# 	debug=True
	# )
	base_url = os.path.dirname(os.path.abspath(__file__))
	settings = dict(
		# 预留view 层的内容配置
		template_path=os.path.join(base_url,"app","templates"),
		static_path=os.path.join(base_url,"app","static"),
		cookie_secret="demo-cookie-secret-change-me",
		login_url="/auth/login",
		xsrf_cookies=True,
		debug=True,
		autoreload=True
	)
	return tornado.web.Application([
			(r"/",IndexHandler),
			(r"/dashboard", DashboardHandler),
			(r"/auth/login",LoginHandler),
			(r"/auth/logout",LogoutHandler),
			(r"/user/list", UserPageHandler),
			(r"/api/user", UserApiHandler),
			(r"/menu/list", MenuPageHandler),
			(r"/api/menu", MenuApiHandler),
			(r"/role/list", RolePageHandler),
			(r"/api/role", RoleApiHandler)
		],
		**settings
	)

if __name__ == "__main__":
	# 启动服务之前,检查并初始化数据库表
	init_db()
	
	# 注入默认超管角色
	roles = RoleRepository.get_all_roles()
	super_role_id = None
	for r in roles:
		if r['code'] == 'super_admin':
			super_role_id = r['id']
			break
	if not super_role_id:
		super_role_id = RoleRepository.create_role("超级管理员", "super_admin", is_system=1)
		
	# 注入默认菜单
	menus = MenuRepository.get_all_menus()
	if not menus:
		sys_id = MenuRepository.create_menu("系统管理", "", "layui-icon-set", 0, 1)
		MenuRepository.create_menu("用户管理", "/user/list", "layui-icon-user", sys_id, 1)
		MenuRepository.create_menu("角色管理", "/role/list", "layui-icon-group", sys_id, 2)
		MenuRepository.create_menu("功能管理", "/menu/list", "layui-icon-app", sys_id, 3)
		# 给超管赋权
		all_menus = MenuRepository.get_all_menus()
		RoleRepository.assign_role_menus(super_role_id, [m['id'] for m in all_menus])

	# 注入默认管理员
	admin_user = UserRepository.get_user_by_username("admin")
	if not admin_user:
		UserRepository.create_user("admin", "admin888", super_role_id)
	else:
		# 确保已存在的 admin 绑定了超管角色
		with get_connection() as conn:
			conn.execute("INSERT OR IGNORE INTO user_roles (user_id, role_id) VALUES (?, ?)", (admin_user['id'], super_role_id))
		
	app = make_app()
	server = HTTPServer(app)
	server.bind(10086)
	# 自动CPU核心数
	server.start()

	print("====== Server 启动成功 ======== 端口：10086 ======",flush=True)
	tornado.ioloop.IOLoop.current().start()