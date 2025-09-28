# 重安网络安全与人工智能科普平台

## 快速开始
建议使用 Python 3.10 环境（项目默认通过 Conda 创建 `chongan` 环境）。

```bash
python -m venv .venv
. .venv/bin/activate  # Windows 请执行 .venv\Scripts\activate
pip install -r requirements.txt

export FLASK_APP=app:create_app
python -c "from app import create_app; from app.seed import run_seed; app = create_app(); ctx = app.app_context(); ctx.push(); run_seed(); ctx.pop()"
flask run
```

## 访问
- 前台：http://127.0.0.1:5000
- 后台：http://127.0.0.1:5000/admin

## 管理员账号
- 初始管理员：**admin** / **admin123**
- 登录地址：http://127.0.0.1:5000/admin/login
- 每次执行种子数据脚本后，账号会自动写入数据库。

### 后台模块路由（均需管理员登录）
- 文章管理：`/admin/articles`（新增 `/admin/articles/new`、编辑 `/admin/articles/<id>/edit`、删除 `/admin/articles/<id>/delete`）
- 科技前沿：`/admin/frontiers`（新增 `/admin/frontiers/new`、编辑 `/admin/frontiers/<id>/edit`、删除 `/admin/frontiers/<id>/delete`）
- 视频中心：`/admin/videos`（新增 `/admin/videos/new`、编辑 `/admin/videos/<id>/edit`、删除 `/admin/videos/<id>/delete`）
- AI 应用：`/admin/ai-apps`（新增 `/admin/ai-apps/new`、编辑 `/admin/ai-apps/<id>/edit`、删除 `/admin/ai-apps/<id>/delete`）
- 指标管理：`/admin/stats`（新增 `/admin/stats/new`、编辑 `/admin/stats/<id>/edit`、删除 `/admin/stats/<id>/delete`）
- 互动问答 & 评论：`/admin/community`（新增 `/admin/community/qa/new`、编辑 `/admin/community/qa/<id>/edit`、删除 `/admin/community/qa/<id>/delete`，评论删除 `/admin/comments/<id>/delete`）
- 合作伙伴：`/admin/partners`（新增 `/admin/partners/new`、编辑 `/admin/partners/<id>/edit`、删除 `/admin/partners/<id>/delete`）
- 平台用户：`/admin/users`（列表展示中心成员信息）



## 普通用户账号（示例）
- 默认示例：**portal@demo.cn** / **portal123**
- 可在前台注册页面自行创建新账号。

> 提示：后台文章/科技前沿编辑页已集成富文本编辑器，支持直接上传图片和排版。


netstat -ano | findstr :5000

for /f "tokens=5" %a in ('netstat -ano ^| findstr :5000') do taskkill /PID %a /F