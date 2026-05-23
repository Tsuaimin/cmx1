import tornado.web

from app.controllers.base import BaseHandler

class IndexHandler(BaseHandler):
	@tornado.web.authenticated
	def get(self):
		self.render("index.html",title="AI智能瞭望系统 - 后台管理",username=self.current_user)

class DashboardHandler(BaseHandler):
	@tornado.web.authenticated
	def get(self):
		self.render("dashboard.html",title="控制台")