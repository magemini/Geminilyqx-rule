# Geminilyqx-rule

把 [mingforge（Ordiluna）](https://mingforge.github.io/) QuantumultX 客户端里常用的 15 条分流规则同步到 GitHub，方便在 Quantumult X 里用稳定的 raw 直链引用。上游仓库为 [mingforge/ios-rules](https://github.com/mingforge/ios-rules)。

同步的规则：Advertising、Google、Gemini、AppleIntelligence、Apple、OpenAI、Netflix、GlobalMedia、WeChat、CHT、Line、PayPal、China、BiliBili、GitHub。

- 规则文件在 `rules/` 目录，一条规则一个 `.list` 文件，文件名即规则名，如 `rules/WeChat.list`、`rules/Advertising.list`。每条都是完整单文件，不拆分。
- `sources.json` 记录每条规则当前的上游直链；`index.json` 记录条数、大小、内容哈希和同步状态。
- 每天自动同步一次，有变化才提交。AppleIntelligence 在上游属于 Extra 规则，本仓库文件名保持 `AppleIntelligence.list`。

## 在 Quantumult X 中引用

在配置文件的 `[filter_remote]` 段加入下面的规则（策略按当前 QX 配置填写，可按自己的策略组名修改）：

```ini
[filter_remote]
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Advertising.list, tag=Advertising, force-policy=REJECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Google.list, tag=Google, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Gemini.list, tag=Gemini, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/AppleIntelligence.list, tag=AppleIntelligence, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Apple.list, tag=Apple, force-policy=苹果服务, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/OpenAI.list, tag=OpenAI, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Netflix.list, tag=Netflix, force-policy=Netflix, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/GlobalMedia.list, tag=GlobalMedia, force-policy=国际媒体, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/GitHub.list, tag=GitHub, force-policy=全球加速, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/WeChat.list, tag=WeChat, force-policy=DIRECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/CHT.list, tag=CHT, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Line.list, tag=Line, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/PayPal.list, tag=PayPal, force-policy=DIRECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/China.list, tag=China, force-policy=DIRECT, update-interval=86400, enabled=true
# BiliBili 已同步但按原配置保持未启用；要用时去掉行首 # 并把 force-policy 改成你的哔哩哔哩策略组
# https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/BiliBili.list, tag=BiliBili, force-policy=DIRECT, update-interval=86400, enabled=false
```

说明：

- GitHub 一条暂填“全球加速”，尚未确认；想走台湾就改成 `force-policy=台湾`。
- BiliBili 默认注释未启用，需要时去掉行首 `#` 并改成合适的策略。

## 同步机制与限制

- 上游直链是 mingforge/ios-rules 仓库里的稳定路径，记录在 `sources.json`；脚本每天按这些直链拉取、校验并比对内容哈希，只更新有变化的文件。
- 某条拉取失败时保留上一版文件，`index.json` 里该条标记 `fetch_failed_kept_previous`，下一轮再试。
- 本仓库为个人学习自用镜像，规则内容版权归 mingforge 及各规则文件头中标注的上游项目所有，请勿商用或推广。
