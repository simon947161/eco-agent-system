# ClimateOS 公益流域月度研究

首轮研究 Tumut 附近的 Blowering 水库。在供水和环境服务承诺相同的条件下，要定储水目标，需要连续多少年的入流、需求、损失和防洪空库容资料？参与者可以保留私有台账，自愿贡献授权摘要、公开资料、计算方法、翻译、反例或独立复核。公众获取免费工具；维护者复核后，将更新发布到网站的[自愿订阅源](https://climateos-thermal-atlas.minshu.chatgpt.site/updates.atom)。异议和修订也应随来源保留。这个名字表示公益研究用途；组织登记情况须另行确认。

**在 Platform 新建项目时，可直接复制这句话作为项目说明或 Playground 的任务。** Playground 提交一次只启动该次会话；服务器与计划程序负责之后每月执行。

> 为 ClimateOS 公益流域项目，在获批预算内每月研究一个公开问题，区分各行业自己的收益与流域公共影响，按同等服务查证来源，交付可复算的结果、费用回执和还缺的证据，供维护者复核后发布给自愿订阅者。

## 在 OpenAI Platform 的第一步

1. 用自己的账号打开 [OpenAI Platform](https://platform.openai.com/)，点左上方项目选择器，选择 **Create project**。建议项目名 `ClimateOS Watershed Commons`。用途可填 **Public-interest watershed research**，网站可填公开流域地图。检查界面列出的数据驻留选项和价格，再点 Create。组织建立项目权限由组织所有者管理。
2. 进入这个项目的 **Settings → Limits**。选择自己同意的美元月额，并设消费提醒。要到额后停止新的请求，打开 **Enforce a hard limit**，核对保存状态。平台按已记录用量执行，可能有轻微延迟。**Model usage** 仅开放本试点使用的 `gpt-6.1-terra`。采用默认全球处理和标准费率时，可使用当前程序的预留计算；若选有额外费用的处理地区，先复核费率与预留再启用。
3. 由项目所有者在 **Members → + Service account** 建立专用服务身份。在 **API Keys** 把它限制到本试点需要的 Responses 写入权限；仅在受控密钥存储中保存秘密值。将项目密钥通过受支持的密钥授权流程配置成**私有研究站服务端**的 `OPENAI_API_KEY`。公网站点、GitHub 内容和聊天都不需要该值。[Platform 项目管理](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform) · [API quickstart](https://developers.openai.com/api/docs/quickstart)
4. 在私有研究站服务端配置 `CLIMATEOS_BUDGET_MICRO_USD`，这是站点所有模型使用的**累计**许可额度，含手动研究及未决占额。1,000,000 单位等于 US$1，应由出资者选择项目累计额。配置完成后确认私有研究页里的模型状态。额度不足会停止；累计额不会因换月自动抬高。[工作台配置说明](../../watershed-launch/README.md)

## 免费演练与正式运行

从仓库根目录用 Node.js 24+ 执行。默认模式离线运行，可在没有账户或密钥时使用。演练直接读取网站既有的有来源记录的气象及书目样本；列出的模型工单是拟执行输入。

```sh
node apps/watershed-portal/pilot/monthly.mjs 2026-12
node --test apps/watershed-portal/pilot/monthly.test.mjs
```

[12 月离线执行回执](offline-2026-12.json)从[Blowering 官方来源记录](../feedback/blowering-storage.json)读到公布库容 1,628,000 ML、2025 年 5 月 14 日历史实存约 585 GL。统一单位后约为 585,000 ML，相当于公布库容约 35.9%。这个比值只描述那一天。演练另复算 2025 年 1 月的 ERA5 地区日值，Cooma 为 104.4 mm、Tumut 为 32.0 mm，各覆盖 31 日。原始查询链接和下载摘要哈希在回执中。求和的结果是区域网格降水深度；计算储水量还要有流域入流时序、用水需求、调度约束、损失和洪水预留。演练的网络和模型调用数均为 0。

正式程序通过现有的[私有研究站](https://climateos-watershed-launch.minshu.chatgpt.site/research)执行。研究服务器持有模型密钥与永久数据库。远程计划程序只使用该站点的服务访问凭据，发送给代码中固定的站点地址。能访问私有工作区的服务凭据必须只交给受信任的执行环境。

| 计划程序设置 | 内容 |
| --- | --- |
| `WATERSHED_SITE_TOKEN` | 私有研究站的受保护服务访问凭据。由站点所有者给受信任的执行环境授权，存为 secret。 |
| `WATERSHED_FUNDED_THROUGH` | 批准到哪个 UTC 月，含该月，格式 `YYYY-MM`。 |
| `WATERSHED_MONTHLY_CAP_MICRO_USD` | 出资者给这个月度程序的数额。低于一次最大预留将跳过付费提交。 |

在这三个值配置好的受信任环境上，`node apps/watershed-portal/pilot/monthly.mjs --execute` 只提交当前 UTC 月的固定工单。问题按区域储水、工厂、农场、渔场、林场五个月轮换，2026 年 12 月从区域储水开始。每月固定工单在同一持久数据库中重放，关闭再开启计划程序也沿用原编号。每月先免费查一个公开行业主题；取得候选题录后提交第一轮，模型最多调用一次。第二轮按上一轮的 DOI 做免费复核。重复发送能恢复免费的后续步骤。数据源空缺、接口中断和模型不确定都会留在状态或回执里。

私有服务把标准请求的最多 8,192 输入和 512 输出 token 保守预留为 **27,136 微美元（US$0.027136）**；真实模型账单见 Platform Usage。额度大于该值也只运行预定的一次模型动作。共享的累计预算是服务端原子检查，待核费用继续占额。月度许可仅覆盖本程序的固定工单，项目里的其他调用另由平台月额及共享累计额度管理。变更定价、模型、持久库或工单编号前，先重新检查保护逻辑。[模型及计价](https://developers.openai.com/api/docs/models/gpt-6.1-terra)

## 怎样每月自动执行和发布反馈

1. [月度工作流](../../../.github/workflows/climateos-watershed-monthly.yml)随本次 PR 提交。合并至默认分支且 GitHub Actions 启用后，定时任务才生效；初始状态只跑免费离线演练。触发器只接受本仓库默认分支上的手工或定时运行。
2. 在该仓库 **Settings → Environments → climateos-monthly** 的配置中加入服务凭据和上表的期限、额度。将仓库 Actions variable `WATERSHED_MONTHLY_ENABLED` 设为 `true` 才允许付费计划。默认手动 **rehearse** 仅执行离线演练。保护该环境，只允许受信任默认分支工作流读取凭据。
3. 工作流的固定时刻是每月 2 日 00:23 UTC，即悉尼冬季 10:23、夏季 11:23。采用 UTC 工单编号允许重复触发时核对同一回执。额度或授权到期时可直接调整下一期配置。[GitHub 定时规则](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
4. 维护者在私有工作区打开当月回执（例如 `/research#run=watershed-monthly-2026-12`），查 DOI、方法、费用和证据缺口。证据足够后编写面向公众的一段摘要，注明资料许可、局限与复核记录，在网站 PR 中编辑 `apps/watershed-portal/feedback/public-updates.json`，审核、构建及部署后进入订阅源。参与者可读、更正、翻译或自愿订阅。每月可公开统计获准贡献数、被独立复算数、对决定产生影响的数目及待补证据。初次上线尚无参与规模或节水成效可报告。

**English operator note.** Use a dedicated Platform project and a server-side Responses key. The default command creates a reproducible offline receipt. A funded execution requires the current UTC month, an unexpired authorization, a monthly allowance and a private Site credential. Each monthly job has at most one model call and one free follow-up after a public metadata check. The durable workspace holds uncertain charges across retries. A maintainer verifies and releases a public summary separately. The workflow is included in the PR. Once merged, paid mode remains off until the owner explicitly enables it and sets its limits and credentials.

**已执行的首次公开检索。** 2026 年 11 月 30 日，线上服务按储水可靠性与枯水序列分别检索，首轮返回四个候选 DOI，第二轮核对所选原始题录。模型调用和模型费用均为零。固定编号的回执已回读，结果可公开复核。[公开检索回执](public-source-check-2026-11-30.json) · [网站反馈](https://climateos-thermal-atlas.minshu.chatgpt.site/updates.atom)
