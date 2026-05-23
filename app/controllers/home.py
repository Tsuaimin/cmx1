import tornado.web

from app.controllers.base import BaseHandler
from app.models.menu import MenuRepository

class IndexHandler(BaseHandler):
	@tornado.web.authenticated
	def get(self):
		# 暂时为了演示，获取所有的菜单并构建树
		# 实际业务中应根据当前登录用户的 role_id 来获取 Menu
		tree = MenuRepository.get_menu_tree()
		self.render("index.html", title="AI智能瞭望系统 - 后台管理", username=self.current_user, menus=tree)

class DashboardHandler(BaseHandler):
	@tornado.web.authenticated
	def get(self):
		self.render("dashboard.html",title="控制台")