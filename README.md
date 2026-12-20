# Door-to-Door Concierge · 统一接入客户端（v2.80）

这是一个**零核心代码、零核心提示词、零本地 API Key** 的统一调用入口。所有核心计算、数据核验与视图渲染均在授权方云端黑盒运行，支持 **电脑 Skill / 任意 MCP 模型平台 / 合作方网站** 三种方式接入，统一由授权方签发专属 Token 管控。

---

## 接入方式一：电脑 / AI Agent（Claude / Cursor / Codex / Antigravity / OpenCode）

1. 向授权方申请网关地址 `gateway_url` 与专属 `access_token`。
2. 写入 `~/.config/dtd-client/config.json`（权限 `chmod 600`）：
   ```json
   {
     "gateway_url": "https://你的授权网关域名",
     "access_token": "dtd_live_ptn_xxxxxxxx_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   }
   ```
3. 将本仓库作为 Skill 安装（或嵌入你自己的 Skill 目录），验证连通性：
   ```bash
   python3 scripts/trip_client.py --check
   ```
   > 本方式启用 **HMAC-SHA256 防重放签名 + 一机一密设备绑定**，原始 Token 永不经网络明文传输，换电脑需联系授权方重置绑定。

---

## 接入方式二：任意支持 MCP 的大模型 / 智能体平台（零本地文件）

在支持 Streamable HTTP MCP 的客户端/平台中新增远程 MCP Server：
- **URL**：`https://你的授权网关域名/mcp`
- **Header**：`Authorization: Bearer <你的专属 access_token>`
- 连接后自动获得黑盒工具 `plan_door_to_door_trip`，调用后直接返回限时专属预览链接。

---

## 接入方式三：合作方网站嵌入（需授权方开通域名白名单）

1. 请授权方为你的网站域名开通白名单（`--allowed-origins https://你的域名`）。
2. 调用 `POST https://你的授权网关域名/v1/plan`（Header 带 `Authorization: Bearer <token>` 与 `Origin: https://你的域名`），获取限时 `preview_url`。
3. 在你的网页中直接嵌入：
   ```html
   <iframe src="<返回的 preview_url>" style="width:100%;height:780px;border:0;border-radius:16px"></iframe>
   ```
   > 预览链接受 `CSP frame-ancestors` 域名锁保护，未经白名单授权的第三方网站无法盗链嵌入；授权吊销时全部链接立即失效。

---

## 授权说明
本仓库仅提供客户端协议，不包含任何核心提示词、业务逻辑或后端源码。专属 Token 仅限授权对象本人/授权站点使用，禁止转借、批量抓取或二次转售。
