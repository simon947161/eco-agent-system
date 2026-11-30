# ClimateOS 流域研究手记

从[公众流域图志](https://climateos-thermal-atlas.minshu.chatgpt.site/)选择行业、试算用量，或直接使用[免费公开研究手记](https://climateos-thermal-atlas.minshu.chatgpt.site/notebook/)。发起人可用手机或电脑进入[双语研究工作区](https://climateos-watershed-launch.minshu.chatgpt.site/research)。登录拥有此站点的 ChatGPT 账号，保留或改写示例，点 **开始研究**。选“检索公开资料”即可开始，结果和中英文界面在同一网址。每次研究可以导出一篇 Markdown 文章以及可独立检查的 JSON。公众可通过[流域共建倡议](../../docs/research/watershed-commons/JOIN_THE_WATERSHED.md)参与讨论。

## 提交一次后台研究

在[私有后台研究页](https://climateos-watershed-launch.minshu.chatgpt.site/research/agent)输入公开问题和本次美元支出目标，确认本次付费后点“开始研究”。出现云端会话编号后可以关闭页面。在另一台电脑用同一账号打开“我的研究记录”，即可取回来源、算式、报告和用量。在[Agents 日志](https://platform.openai.com/logs?api=agents)选择密钥所属项目，用会话编号核对。

本页通过服务端调用 Agents API。Web Search 打开过的网页和仅列出的引用分别展示。服务器用提交的输入复算算术，原始输入另需对照来源。每次任务使用一个稳定编号，创建结果不明时按该编号查询。经费按美分提交，OpenAI 的会话支出控制可能延迟或超额。站内累计授权从服务端环境读取，每次已接受的任务继续占用其预留经费。已记录用量和最终账单可能不同。

## 一次研究怎样完成

| 公约的原则 | 程序交付什么 |
| --- | --- |
| 每个场地有共同档案 | 记录可公开的场地简称、要保持的服务、设想的改变和问题。家中账单或住址请留在自己手中。 |
| 每个改变可核查 | 保留原问题和比较条件。第一轮检索相关文献，第二轮沿候选 DOI 追问缺少什么测量、怎样复核；证据不足时提前停。 |
| 人和 AI 的贡献可复核 | 客户端、检索程序与可选模型的步骤分别记录，保留输入指纹、来源链接、时间、回执编号、两轮的关联及停止原因。 |
| 逐步连接场地与环境 | 论文目录能提示该查什么。真实场地的净效果仍要补足同等服务基线、实测与受纳环境证据。 |

研究完成后可点“下载文章”。文件是适合 GitHub 或 Hashnode 编辑器的 Markdown 草稿。工作台把记录保存在发起人专用的数据库，运营者决定哪些材料可公开。[首轮示例文章](evidence/first-article.md) · [首轮实际执行回执](evidence/first-cycle.json)

## 给客户端和接班的 Codex

`POST /api/cycles` 接收以下对象。客户端生成一个新 id 标识一种输入，网络超时后用同一 id 和相同输入重试。回包包括第一轮、可能的第二轮及停止原因。每次点击最多两轮，此后等待下一个问题。私有站点外部调用者需要该站点的服务访问授权，令牌仅传给所属站点的 `OAI-Sites-Authorization` 标头，浏览器则使用站点登录。公开源码和免费模式都不授予他人访问这个工作台的权利。

```json
{
  "id": "24a133f2-bb56-4e49-b775-d3030fd36321",
  "language": "zh",
  "mode": "public",
  "site": "示例河段",
  "service": "同一河段每周一次水情观察",
  "change": "邀请农户与下游居民共同记录水况",
  "question": "怎样让不同志愿者的水质观测相互核对？"
}
```

- `GET /api/status` 查询免费检索和模型模式是否可用。
- `POST /api/runs` 可单独执行一轮。`GET /api/runs` 读取最近记录，`GET /api/runs/{id}` 按编号重读原回执。
- `GET /api/runs/{id}/article.md` 生成文章，导出操作不使用模型。
- 公众资料路径调用 Crossref 的文献元数据服务，主题检索只发出程序选定的检索词。每条题录指向来源；全文和数据的使用许可须分别查验。[Crossref API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)

## 经费开关

默认模型预算为零。将来决定投入时，给服务端配置项目专用的 `OPENAI_API_KEY` 和 `CLIMATEOS_BUDGET_MICRO_USD`（项目累计模型预算，1,000,000 单位等于 1 美元）。托管端通过 OpenAI Developers 的项目密钥授权及站点密钥设置办理，密钥只存在服务端。资助方决定总额。环境变量本身不会发起请求，选择“请模型分析”才允许首轮调用一次模型。第二轮使用免费检索。

服务端在数据库里为每个模型请求先预留上限，并发工单共用同一本账，无法确认提供方用量时保留占额。已知用量按保守费率估算，实际账单以提供方为准。预算仅覆盖此工作台发起的模型请求，其他应用使用同一密钥的开支须另行核对。调整模型或价格前应同步复核预留逻辑。[模型说明及费率](https://developers.openai.com/api/docs/models/gpt-6.1-terra)

## 构建和重放

在包含此提交的仓库中进入 `apps/watershed-launch`，使用 Node.js 24 或更新版本。无需安装第三方包。

```sh
npm test
npm start
```

本地入口为 `http://127.0.0.1:8767`。数据存在本地 SQLite，下次启动会继续使用。生产版本使用独立的托管数据库和仅限所有者的站点访问控制。部署其他副本时，要在允许请求进入程序前设置身份与访问边界。

**本轮纪要**　程序的验收问题是“给它一个问题，能否自己找到候选来源、进行一次有出处的追问、写成文章并重读同一回执”。接下来可以用新的流域问题观察检索质量。首个付费模型回执、持续无人值守运营和实际场地成效要分别验证。
