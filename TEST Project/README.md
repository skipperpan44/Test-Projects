# 自助洗车站点小程序 DEMO

## 目录结构
- `backend/` Django + DRF 后端
- `miniprogram/` 微信小程序前端（原生）

## 后端启动
1. 进入后端目录：
   - `cd D:\WorkSpace\Codex Projects\TEST Project\backend`
2. 安装依赖：
   - `python -m pip install -r requirements.txt`
3. 迁移数据库：
   - `python manage.py migrate`
4. 初始化演示数据：
   - `python manage.py seed_demo`
5. 启动服务：
   - `python manage.py runserver 0.0.0.0:8000`

## 前端启动
1. 使用微信开发者工具打开 `D:\WorkSpace\Codex Projects\TEST Project\miniprogram`
2. `project.config.json` 中的 `appid` 为占位 `touristappid`，请替换为真实 `appid`
3. 如果后端地址有变化，修改：
   - `miniprogram/utils/config.js` 中 `BASE_URL`

## 登录与演示逻辑
- Demo 默认强制使用 `openid_demo` 作为登录用户（便于展示收藏与订单）。
- 如需关闭该行为，修改 `backend/.env`：
  - `DJANGO_FORCE_DEMO_OPENID=false`

## 主要接口
- `POST /api/auth/wx-login`
- `GET /api/stations`
- `GET /api/stations/{id}`
- `GET /api/stations/{id}/bays`
- `GET /api/packages?station_id=...`
- `POST /api/orders`
- `GET /api/orders`
- `POST /api/orders/{id}/start`
- `GET /api/favorites`
- `POST /api/favorites`
- `DELETE /api/favorites/{id}`
- `POST /api/feedback`

## 美术资源说明
- 当前占位图：`miniprogram/assets/banner.png` `miniprogram/assets/logo.png` `miniprogram/assets/station-placeholder.png`
- 可替换为线上免费资源或品牌素材
## 离线演示模式
- 默认开启离线演示模式，若 `appid` 为 `touristappid` 或后端不可达，将自动使用本地 mock 数据渲染页面。
- 如需强制使用真实后端：
  - 修改 `miniprogram/utils/config.js` 中 `DEMO_OFFLINE_FORCE=false`、`DEMO_OFFLINE_DISABLE=true`
- 如需强制使用 mock：
  - 修改 `miniprogram/utils/config.js` 中 `DEMO_OFFLINE_FORCE=true`

## 微信认证配置
- 在 backend/.env 中填写：
  - WECHAT_APPID=你的appid
  - WECHAT_SECRET=你的secret
- 真实登录依赖以上配置

## 登录流程
- 未登录进入小程序会跳转到登录页
- 登录成功后自动返回来源页面

## Mock SMS 登录（真机调试）
- 获取验证码接口会在后端控制台打印验证码
- 建议将 BASE_URL 改为局域网 IP：如 http://192.168.1.10:8000/api

## 订单详情操作
- 订单列表点击进入详情
- 待支付/已支付可退订，进行中可结算，操作后释放工位

## 重要编码提示（避免TabBar/导航栏乱码）
- **app.json 必须为 UTF-8 无 BOM**，否则 TabBar/导航栏会乱码。
- 修改 app.json 请使用无 BOM 写入（不要用 Set-Content -Encoding UTF8）。
- 如再次乱码，优先重写 app.json 并去除 BOM。

## OA 看板
- 创建管理员：python manage.py createsuperuser
- 访问后台：/admin/
- 访问看板：/ops/dashboard/?days=7
