# R.E.D 速报微信推送

抓取 https://push.welove.red 的公开接口，发现新速报时通过 WxPusher 推到微信。

## 一次性设置（只需做一次）

1. 打开仓库 Settings → Secrets and variables → Actions
2. 点 **New repository secret**
3. Name 填 `SPT`
4. Secret 填你的 `SPT_...` 开头的密钥
5. 保存

## 工作原理

- GitHub 每 5 分钟触发一次，每次连续轮询约 4.5 分钟（30 秒一次）
- 用 `state.json` 记录已推送过的消息 id，避免重复
- 成员、类别筛选在 `config.json` 里改：`members` 空数组 = 全部

## 手动测试

Actions 页面 → RED Alert → Run workflow，跑完看日志有没有「推送成功」。
