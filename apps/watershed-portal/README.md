# ClimateOS 流域图志 · Watershed atlas

[中文地图](https://climateos-thermal-atlas.minshu.chatgpt.site/) · [English map](https://climateos-thermal-atlas.minshu.chatgpt.site/?lang=en) · [公开研究手记](https://climateos-thermal-atlas.minshu.chatgpt.site/notebook/) · [发起人研究工作区](https://climateos-watershed-launch.minshu.chatgpt.site/research)

[流域共建与三个月水量工具](https://climateos-thermal-atlas.minshu.chatgpt.site/commons/) · [订阅已发布反馈](https://climateos-thermal-atlas.minshu.chatgpt.site/updates.atom) · [配置公益月度 API 项目](pilot/README.md)

第一次使用可以从一个熟悉的场地开始。四个页面连到同一张原创流域示意图。选择设施了解一日流程，填写少量数据算用量，或从表计导入自己的记录。每个行业保留自己的服务尺度和公开资料入口。

| 行业和示例服务 | 年度估算 | 需要研究的环境联系 |
|---|---|---|
| 食品工厂的冷藏和清洗 | 每班用电 × 班数，按选填单价估算费用 | 冷凝热能否预热洗水，取决于温度、流量和同期需求。原有[工厂全景与研究证据](https://climateos-thermal-atlas.minshu.chatgpt.site/factory-atlas/)仍可访问。 |
| 农场灌溉 | 每次取水 × 次数，可估算取水成本 | 取水、作物消耗和回流水须区分。 |
| 养殖池塘供氧 | 曝气平均功率 × 每日运行时数 × 天数 | 需要溶氧和相同养殖要求才能判断运行改变。 |
| 林场集运 | 每班柴油 × 班数，可估算燃料费 | 相同采运量、道路和缓冲带决定比较条件。 |

CSV 支持区间用量和累计表读数。导入、检查与汇总在浏览器完成。记录按表与单位处理，有效日期用于匹配地区天气。年度估算和实测期间的合计分开呈现。智能表或 AI 工具可以先导出模板格式。

Cooma、Tumut 的离线历史样本为 2025 年 1 月 ERA5 格点资料。自选日期的公开档案查询由访客主动触发，使用条件随入口展示。Google 地图链接定位城镇。动画为四行业地形关系示意，场地位置、气温响应、邻居身份及下游作用均需要真实证据。公开手记只以预设行业主题请求 Crossref 题录和对应 DOI 元数据；私人研究问题留在浏览器。进入发起人的独立工作区时仅带语言和行业。

## Build and verify

With Node.js 22 or later:

```sh
node --test apps/watershed-portal/tests/*.test.mjs
node apps/watershed-portal/build-public.mjs /tmp/climateos-portal
python3 -m http.server 8080 --directory /tmp/climateos-portal
```

Open the homepage or the same-origin paths `/places/factory/`, `/places/farm/`, `/places/fishery/`, `/places/forest/` and `/notebook/`. Add `?lang=en` for English. The factory drill-down preserves the map, full daily timeline and evidence from [PR #194](https://github.com/simon947161/eco-agent-system/pull/194) at commit `16871a0b04f638a438f9f306c907a46d091ebb70`. The studio research server and tests are in [watershed-launch](../watershed-launch/README.md).

## 从地形到政府规划

地图、等高线和 A–B 剖面共享合成高程。高地经营林与近水缓冲林有各自的位置和功能。图中的跨河桥轴垂直于桥位河道切线。坡脚灌田、近水阶地养殖池和工厂阶地均可点击。这套关系只描述示意谷地；在真实工程中还要复核测绘、洪水位与运营条件。

政府入口可调整三个月来水、供水需求、生态下泄、损失、期末保有量和预留空库容，反推最低期初蓄水。示例默认期初实有 12 ML，需要 17 ML；录入 17 ML 后缺供和期末缺口都归零。[Blowering 官方事实卡](feedback/blowering-storage.json)另列已发表库容、带日期的历史蓄水以及缺少的规划资料。实际水权和配水以辖区已公布规则为据。

家庭或场地先在本机了解自己的水、电或燃料。愿意公开的人可预览贡献草稿，选择可公开的来源和用途，再自行提交。研究者复算、引用、纠错后，维护者可将获准公布的结论写入 [更新记录](feedback/public-updates.json)。网站发布时生成同一份 Atom，读者通过订阅器收到更新。参加、登记住址、捐款或给项目提供私有账单均不是使用台账的条件。

月度公益试点的[配置说明](pilot/README.md)包括 Platform 项目、专用密钥、双层预算、授权到期与回执。第一次用公开样本的[离线演练](pilot/offline-2026-12.json)实际产生零次网络和模型调用。候选资料、API 用量和下游环境效果分别记录。

## 本轮纪要

- 愿望和决定：用一张能走进去的地图，把日常经营与公共研究连起来。第一次使用只需认识自己的行业。
- 推理和边界：用户先得到自己能核对的用量或费用，再把实际记录与同日地区天气并排看。归因需要独立的现场和对照证据。
- 待验证：请一位首次使用者从其真实账单中自选可分享的最小样本，检验字段、单位和异常提示是否读得懂；地块级匹配以及设备厂商直连仍需授权和适配。
- 下一步 API 任务可限定为：从一个已同意的场地读取约定格式的去标识摘要，复核单位、时间和同等服务，返回可重算的比较及缺项。费用和外部操作另行授权。
- 项目索引：四行业、场地台账、表计清洗、地区天气、流域公约、公开手记、可复核的贡献。

本次讨论把目标定在一个可检验的互惠关系：参与者先能解决自己的一个问题，可另选一项资料加入公共研究。首题是 Tumut 河枯水期目标储量的证据缺口。首轮招募应观察有几份贡献得到独立复算、几项结论确实帮助了决定。待验证项包括长期来水、服务需求与法定运行条件。项目索引：河谷地形、剖面、Blowering、枯水与洪水情景、流域共建、月度研究、订阅反馈。
