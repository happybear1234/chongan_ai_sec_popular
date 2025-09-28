from pathlib import Path

path = Path("app/blueprints/admin/routes.py")
text = path.read_text(encoding="utf-8")
replacements = {
    "flash(\"登录成功，欢迎回来�":": "flash(\"登录成功，欢迎回来。\",
    "flash(\"用户名或密码不正确":": "flash(\"用户名或密码不正确\",
    "flash(\"已退出登录":": "flash(\"已退出登录。\",
    "flash(\"文章已保存":": "flash(\"文章已保存。\",
    "flash(\"文章已删除":": "flash(\"文章已删除。\",
    "flash(\"前沿资讯已保存":": "flash(\"前沿资讯已保存。\",
    "flash(\"前沿资讯已删除":": "flash(\"前沿资讯已删除。\",
    "flash(\"视频资源已保存":": "flash(\"视频资源已保存。\",
    "flash(\"视频已删除":": "flash(\"视频已删除。\",
    "flash(\"AI 应用信息已保存":": "flash(\"AI 应用信息已保存。\",
    "flash(\"AI 应用已删除":": "flash(\"AI 应用已删除。\",
    "flash(\"指标已保存":": "flash(\"指标已保存。\",
    "flash(\"指标已删除":": "flash(\"指标已删除。\",
    "flash(\"问答已保存":": "flash(\"问答已保存。\",
    "flash(\"问答已删除":": "flash(\"问答已删除。\",
    "flash(\"评论已删除":": "flash(\"评论已删除。\",
    "flash(\"合作伙伴信息已保存":": "flash(\"合作伙伴信息已保存。\",
    "flash(\"合作伙伴已删除":": "flash(\"合作伙伴已删除。\",
}
for old, new in replacements.items():
    if old in text:
        text = text.replace(old, new)
path.write_text(text, encoding="utf-8")
