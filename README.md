# Door-to-Door Trip Concierge · Partner Thin-Client Skill (v2.71)

这是一个**面向受邀好友与合作方的薄壳接入 Skill**，可直接嵌入其他 AI Agent / Skill 体系中使用。

## 特点
- **零第三方依赖**：纯 Python 3 标准库，无需 `pip install`，无需在本地申请或配置高德/飞常准/12306 密钥。
- **3 步私享礼宾视图**：返回可交互的 3 步礼宾出行方案（支持黑曜石夜航/日光白双境切换、3D 登机卡、航程仪表、HUD 路线图与天气贴心清单）。
- **防盗与单人专属保护**：
  - **HMAC-SHA256 签名认证**：请求签名不传输明文 Token，带时间戳与随机 Nonce 防重放；
  - **一机一密自动绑定**：专属 Token 首次调用自动绑定当前设备，禁止转借他人电脑使用（换机需联系授权方重置）；
  - **两种安全交付形态**：支持「限时阅后即焚托管链接」与「防扒封包 + 专属明暗水印单文件 HTML」。

## 快速接入（3 步）

1. **向授权方申请开通**：获取网关地址 `gateway_url` 与专属 `access_token`（`dtd_live_ptn_...`）。
2. **写入本机配置**（`~/.config/dtd-client/config.json`，建议权限 `chmod 600`）：
   ```json
   {
     "gateway_url": "https://你的授权网关地址",
     "access_token": "dtd_live_ptn_xxxxxxxx_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   }
   ```
3. **验证授权与设备绑定**：
   ```bash
   python3 scripts/trip_client.py --check
   ```
4. **直接调用或嵌入你的 Skill**：
   ```bash
   python3 scripts/trip_client.py \
     --from "上海市宝山区馨佳园十街坊" --from-city 上海 \
     --to "北京市东城区王府井步行街" --to-city 北京 \
     --date 2026-12-26 --arrive 18:00 --mode rail
   ```

## 使用约定
- 本包仅提供薄壳客户端接入能力；服务端核心算法、多源数据核验逻辑与 UI 渲染引擎保留全部版权。
- 专属 Token 与输出方案仅限被授权人本人使用，禁止转借他人、批量抓取、去除水印或二次商售；异常跨设备/多 IP 调用将触发自动拦截。
