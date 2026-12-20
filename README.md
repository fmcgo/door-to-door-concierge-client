# Door-to-Door Concierge Skill (`door-to-door-concierge`)

标准 Agent Skill 仓库格式（兼容 `npx skills add` / Claude Code / Cursor / Codex / Antigravity / Windsurf / OpenCode）。

> 本仓库仅包含**极简黑盒客户端协议**（零核心提示词、零核心算法、零第三方 API Key）。所有核心计算与渲染均在授权方私有云端运行，**必须由授权方签发专属 Token 后方可调用**。

---

## 一行命令安装（标准 GitHub Skill 方式）

```bash
npx skills add fmcgo/door-to-door-concierge-client
```

或指定子目录精确安装：
```bash
npx skills add https://github.com/fmcgo/door-to-door-concierge-client/tree/main/skills/door-to-door-concierge
```

---

## 安装后配置授权（2 步即可用）

1. 向授权方申请网关地址 `gateway_url` 与专属 `access_token`。
2. 写入 `~/.config/dtd-client/config.json`（权限 `chmod 600`）：
   ```json
   {
     "gateway_url": "https://你的授权网关域名",
     "access_token": "dtd_live_ptn_xxxxxxxx_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   }
   ```
3. 验证连通性与设备绑定：
   ```bash
   python3 skills/door-to-door-concierge/scripts/trip_client.py --check
   ```
   > 启用 **HMAC-SHA256 防重放签名 + 一机一密设备绑定**，原始 Token 永不经网络明文传输；换电脑需联系授权方重置绑定。

---

## 其他两种免装文件接入方式

### 方式二：任意支持 MCP 的大模型 / 智能体平台
新增远程 Streamable HTTP MCP Server：
- **URL**：`https://你的授权网关域名/mcp`
- **Header**：`Authorization: Bearer <你的专属 access_token>`
- 连接后自动获得黑盒工具 `plan_door_to_door_trip`。

### 方式三：合作方网站嵌入
由授权方开通网站域名白名单后，调用 `POST https://你的授权网关域名/v1/plan` 获取限时 `preview_url`，在页面中嵌入：
```html
<iframe src="<preview_url>" style="width:100%;height:780px;border:0;border-radius:16px"></iframe>
```
