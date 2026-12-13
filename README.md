# vpngate-sub

日本 + 韩国 VPN Gate 家宽节点订阅（Mihomo / Clash Meta 格式），GitHub Actions 每 3 小时自动刷新一次。

- 订阅文件：`vpngate-jp-kr.yaml`
- 最近一次实测结果：`status.json`
- 生成脚本 `scripts/build_clash.py` 取自 [erick-hj010/vpngate-auto-sub](https://github.com/erick-hj010/vpngate-auto-sub)（commit fc93fad）
- 客户端内核需支持 OpenVPN 出站（Mihomo ≥ 1.19.34 已验证）

刷新失败或全部节点不通时不会覆盖旧文件。节点是公开的志愿者节点：别用来登录重要账号或付款。
