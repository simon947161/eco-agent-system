# CLIMATEOS–BOX–001 P0 · 产品与制造可行性

**2026-12-09 · Draft for Founder Review · 研究交付，不是产品放行。**

控制任务：[Issue #223](https://github.com/simon947161/eco-agent-system/issues/223)。真实 [ACK](https://github.com/simon947161/eco-agent-system/issues/223#issuecomment-7542332240) 已在研究前提交并逐字回读。当前 DELL-DORA 执行；GPU01 现场诊断不在本轮。

建议：保留一个双探头 Field 节点作为后续验证候选；**制造、销售、部署 HOLD**。公开信息支持模块化方案值得继续验证，但没有证明探头在当地土壤中的精度、客户需求、量产成本或商标/专利可用性。目标零售价不是承诺。

## 阅读顺序

1. [中文决策简报](FOUNDER_BRIEF_ZH.md)：结论、数字、Founder 待决事项。
2. [架构与复用](ARCHITECTURE_REUSE.md)：固定基线、一个权威存储、设备薄适配层、离线和隐私边界。
3. [传感器矩阵](SENSOR_MATRIX.md)与[科学设计](SCIENCE_AND_DATA.md)：测量、推导、拒绝和准入条件。
4. [市场与知识产权](MARKET_IP.md)、[中国制造与合规](MANUFACTURING_COMPLIANCE.md)。
5. [BOM、定价与能源](ECONOMICS_ENERGY.md)：假设、成本口径、敏感性与失败场景。
6. [实际验证](TEST_EVIDENCE.md)、[执行记录](EXECUTION_RECEIPT.md)、[路线与决策](ROADMAP_GATES.md)、[Conversation Radar](CONVERSATION_RADAR.md)。
7. [来源索引](SOURCES.md)、[机器可读来源](sources.json)、[固定基线](baseline_pins.json)。

## 复算

仅 Python 标准库；无安装、网络请求、环境数据下载、设备驱动、模型 API 或常驻进程。在本目录依次运行：

```powershell
python models.py
python scenarios.py
python test_models.py
python verify_package.py
```

固定输入：[inputs.json](inputs.json)、[合成场景](synthetic_case.json)。实际输出：[计算](evidence/calculated_results.json)、[敏感性](evidence/sensitivity.json)、[测试](evidence/test_results.json)。重新运行会更新本研究包的 evidence 文件，不访问生产。

## 证据标识

- **观察**：来源页面返回的公开价格、规格和固定 Git 内容；不是独立实验。
- **假设**：批量采购成本、良率、NRE、客户需求、功耗工况、季节日照。
- **计算**：用明确输入得到的可复算结果；不证明输入真实。
- **解释/建议**：基于上述证据的研发取舍。
- **未验证**：现场精度、设备功耗、射频/防水/认证、需求、FTO、量产报价和供应商能力审计。

半天上限、A$0 增量支出。未采购、未联系供应商、未建设硬件、未部署、未合并、未改生产/采集器/自动化。Staging HOLD、DESF P2-B/C1、PR187 及原有科学冻结保持；本研究不能成为解冻凭据。
