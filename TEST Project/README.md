# 自助洗车站点小程序 DEMO

## 文档入口
- 开发者指南：`docs/开发者指南.md`
- 甲方测试说明书：`docs/甲方测试说明书.md`

## 快速启动（后端）
1. 进入后端目录：`cd D:\WorkSpace\Codex Projects\TEST Project\backend`
2. 安装依赖：`python -m pip install -r requirements.txt`
3. 迁移数据库：`python manage.py migrate`
4. 初始化演示数据（只需执行一次）：`python manage.py seed_demo`
5. 启动服务：`python manage.py runserver 0.0.0.0:8000`

## 快速启动（小程序）
1. 开发者工具导入 `D:\WorkSpace\Codex Projects\TEST Project\miniprogram`
2. `project.config.json` 中替换 `appid`
3. 真机调试时将 `miniprogram/utils/config.js` 的 `BASE_URL` 改为局域网 IP

## Mock SMS 登录（演示）
- 获取验证码会打印在后端控制台：`[SMS DEMO] phone=... code=...`
- 登录成功后会写入本地 token

## 编码提示（重点）
- **`app.json` 必须是 UTF-8 无 BOM**，否则 TabBar/导航栏会乱码
- 修改 JSON/WXML/WXSS 时请确保无 BOM

## 资源与许可
- 轮播图来自 Pexels/Pixabay
- 图标来自 Icon-icons 与 Google Material Icons

## OA 看板
- 创建管理员：`python manage.py createsuperuser`
- Django Admin：`/admin/`
- 运营看板：`/ops/dashboard/?days=7`