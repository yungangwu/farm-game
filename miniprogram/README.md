# 微信小程序版 - 快乐农场 FarmJoy

基于 Web H5 版改写的微信小程序版本。

## 快速开始

### 1. 注册微信小程序
- 前往 [微信公众平台](https://mp.weixin.qq.com/) 注册小程序账号
- 获取 **AppID**

### 2. 导入项目
1. 下载 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 打开开发者工具 → 导入项目
3. 选择 `miniprogram/` 目录
4. 填入你的 AppID

### 3. 配置后端地址
修改 `miniprogram/app.js` 中 `globalData.serverUrl` 为你的后端API地址。

### 4. 配置后端
后端已适配微信登录：

```bash
# 在 backend/.env 中添加
WX_APPID=你的小程序AppID
WX_APP_SECRET=你的小程序AppSecret
```

后端会自动创建 `/api/v1/auth/wx-login` 端点处理微信登录。

### 5. 服务器域名配置
在微信小程序后台 → 开发管理 → 开发设置 → 服务器域名中添加：
- request合法域名: `https://your-server.com`
- socket合法域名: `wss://your-server.com`

## 项目结构

```
miniprogram/
├── app.js              # 小程序入口（自动登录/全局状态）
├── app.json            # 路由/tabBar/窗口配置
├── app.wxss            # 全局样式（主题色/通用组件）
├── project.config.json # 开发者工具配置
├── sitemap.json        # 站点地图
├── images/             # 图标资源
├── utils/
│   ├── auth.js         # 微信登录封装（wx.login/openid）
│   ├── request.js      # 网络请求封装（token拦截/自动重试）
│   └── crops.js        # 25种作物数据
└── pages/
    ├── index/          # 🌾 农场主页（种植/收获/除草杀虫）
    ├── shop/           # 🏪 商店（种子/道具/装饰）
    ├── bag/            # 🎒 背包（仓库/出售）
    ├── friends/        # 👥 好友（访问/偷菜/消息）
    ├── rank/           # 🏆 排行榜（金币/等级/好友）
    └── profile/        # 👤 个人中心（签到/成就/设置）
```

## 与 Web 版的差异

| 特性 | Web H5 | 小程序 |
|------|--------|--------|
| 渲染 | Canvas等距视角 | 2D网格(WXML) |
| 登录 | 用户名/密码 | wx.login(自动) |
| API认证 | Bearer JWT | Bearer JWT |
| 请求 | fetch | wx.request |
| 推送 | WebSocket | wx.connectSocket |
| 分享 | URL链接 | 小程序分享卡片 |

## 后端改动（适配小程序）

1. **User模型** 新增 `openid` 字段
2. **新增接口** `POST /api/v1/auth/wx-login` — code换openid自动注册
3. **配置项** 新增 `WX_APPID` / `WX_APP_SECRET`
4. **依赖** 新增 `httpx`（调用微信JSAPI）
