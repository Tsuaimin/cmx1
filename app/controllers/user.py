import tornado.web
import json
from app.controllers.base import BaseHandler
from app.models.user import UserRepository

class UserPageHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("user/list.html", title="用户管理")

class UserApiHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        # 供 Layui Table 使用的数据接口
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        users, total = UserRepository.get_users_list(page, limit)
        self.write({
            "code": 0,
            "msg": "",
            "count": total,
            "data": users
        })

    @tornado.web.authenticated
    def post(self):
        # 统一处理增删改等操作
        action = self.get_argument("action", "")
        
        if action == "add":
            username = self.get_argument("username", "").strip()
            password = self.get_argument("password", "").strip()
            if not username or not password:
                return self.write({"code": 1, "msg": "用户名和密码不能为空"})
            
            if UserRepository.create_user(username, password):
                self.write({"code": 0, "msg": "添加成功"})
            else:
                self.write({"code": 1, "msg": "添加失败，用户名可能已存在"})
                
        elif action == "edit":
            user_id = int(self.get_argument("id", 0))
            username = self.get_argument("username", "").strip()
            password = self.get_argument("password", "").strip()
            if not user_id or not username:
                return self.write({"code": 1, "msg": "参数错误"})
                
            if UserRepository.update_user(user_id, username, password if password else None):
                self.write({"code": 0, "msg": "修改成功"})
            else:
                self.write({"code": 1, "msg": "修改失败，用户名可能已存在"})
                
        elif action == "delete":
            user_id = int(self.get_argument("id", 0))
            if not user_id:
                return self.write({"code": 1, "msg": "参数错误"})
            UserRepository.delete_user(user_id)
            self.write({"code": 0, "msg": "删除成功"})
            
        elif action == "batch_delete":
            ids_str = self.get_argument("ids", "")
            if ids_str:
                ids = [int(i) for i in ids_str.split(",") if i.strip().isdigit()]
                UserRepository.delete_users(ids)
            self.write({"code": 0, "msg": "批量删除成功"})
            
        else:
            self.write({"code": 1, "msg": "未知操作"})
