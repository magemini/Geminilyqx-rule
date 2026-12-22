# Geminilyqx-rule

把 [MagicRule](https://magicrule.pages.dev/#/c/QuantumultX) QuantumultX 分类里常用的 15 条分流规则同步到 GitHub，方便在 Quantumult X 里用稳定的 raw 直链引用。

同步的规则：Advertising、Google、Gemini、AppleIntelligence、Apple、OpenAI、Netflix、GlobalMedia、WeChat、CHT、Line、PayPal、China、BiliBili、GitHub。

- 规则文件在 `rules/` 目录，一条规则一个 `.list` 文件，文件名即规则名，如 `rules/WeChat.list`。Advertising 太大（约 11 MB），拆成 `Advertising-1.list` 到 `Advertising-5.list` 五个文件，引用时五条都要加，策略都用 REJECT。
- `sources.json` 记录每条规则当前的上游直链；`index.json` 记录中文名、条数、更新时间和同步状态。
- 每天自动同步一次，有变化才提交。MagicRule 会挡 GitHub Actions 的 IP（拉取返回 404），所以同步不在 Actions 里跑，仓库里的 workflow 已在脚本中设为跳过。

## 在 Quantumult X 中引用

在配置文件的 `[filter_remote]` 段加入需要的规则，例如：

```ini
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Advertising-1.list, tag=Advertising-1, force-policy=REJECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Advertising-2.list, tag=Advertising-2, force-policy=REJECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Advertising-3.list, tag=Advertising-3, force-policy=REJECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Advertising-4.list, tag=Advertising-4, force-policy=REJECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Advertising-5.list, tag=Advertising-5, force-policy=REJECT, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/Google.list, tag=Google, force-policy=台湾, update-interval=86400, enabled=true
https://raw.githubusercontent.com/magemini/Geminilyqx-rule/main/rules/WeChat.list, tag=WeChat, force-policy=DIRECT, update-interval=86400, enabled=true
```

把 `force-policy` 换成你自己配置里的策略组名即可；不写 `force-policy` 时，使用规则文件内自带的策略名（即规则名本身），需要在 `[policy]` 里有同名策略组。注意顺序：去广告规则放前面，直连规则（WeChat、PayPal、China）按原配置顺序排。

## 同步机制与限制

- 上游直链带内容哈希、会随规则更新变化，且只在 MagicRule 站内通过人机验证后显示，所以直链记录在 `sources.json` 里人工维护，脚本每天按这些直链拉取并核对公开索引的更新时间。
- 若某条规则上游已更新但直链内容没变（或直链失效），`index.json` 里该条会标记 `needs_link_refresh: true`，仓库保留上一版文件，等人工补拿新直链后恢复更新。
- 本仓库为个人学习自用镜像，规则内容版权归 MagicRule 及各规则文件头中标注的上游项目所有，请勿商用或推广。
