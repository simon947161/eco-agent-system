# 实际验证与证据范围

**可在已审查范围内分享，附限制。** 已完成算术和拒绝路径验证；无硬件、田间精度、太阳能续航、射频、防水、运输或认证验证。

## 本轮实际命令

DELL-DORA，现有Python3.14.6标准库；在本研究目录执行（实际解释器路径未写进可移植脚本）：

```powershell
& 'C:\Users\doras\AppData\Local\Programs\Python\Python314\python.exe' models.py
& 'C:\Users\doras\AppData\Local\Programs\Python\Python314\python.exe' test_models.py
& 'C:\Users\doras\AppData\Local\Programs\Python\Python314\python.exe' scenarios.py
& 'C:\Users\doras\AppData\Local\Programs\Python\Python314\python.exe' verify_package.py
```

四项已实际完成，输出分别为 [calculated_results.json](evidence/calculated_results.json)、[test_results.json](evidence/test_results.json)、[sensitivity.json](evidence/sensitivity.json)。包检查输出 [package_checks.json](evidence/package_checks.json)，哈希清单 [package_manifest.json](evidence/package_manifest.json)。包检查首次运行发现自身生成结果的链接先于文件创建；已明确识别本次生成的两项产物并复查，其他缺失链接仍拒绝。

35个不同测试，0失败、0错误、0跳过。首次测试记录的计时约0.0023秒（仅unittest，不含启动/研究）；时间字段保存执行器实际返回的带偏移ISO值，不能仅按字段名假定UTC。无旧PR套件复跑，不把PR222既有40项检查记入本轮结果。

## 独立复算与故障证据

- 成本：独立逐项手加千台BOM137.30，再核对良率/关税/物流/GST/渠道/NRE和贡献公式。汇率方向与往返、单台完整NRE、良率下降、零良率拒绝、30%成本上限重构。
- 能源：独立手算探头2×0.5W×10秒×96/3600=0.266667Wh；电池13.056Wh；冬季假设3.3Wh/日。检查零太阳、持续通电故障、采样/重试增加。
- 科学：手算TAW72mm、D40mm、Ks8/9及次日D；独立固定数核对Penman-Monteith；27组湿/干边界的质量恒等式包含在一个测试内，不夸大独立试验数量。
- 拒绝：真实数据、点位冒充剖面、NULL/缺测/NaN、错单位、缺校准/QC、未来信息、时区/陈旧、层重叠/缺口/根深、错误FC/WP、效率0、负雨、冻/盐、未知强迫、过大时间步。
- 审阅与上限：误差跨阈值不给单值；超毛水量上限拒绝；湿场景无触发。

所有“失败场景”均为代码输入/算术情景，未切断实体电源、未操作传感器、未注入生产故障。没有模拟真实设备故障已解决的结论。

## 资料/交付核验

40条来源登记包含动态页面差异、索引线索和访问失败，不等于40项独立产品验证。ATMS结果未取得；CIPO同名CLIMATEOS线索来自官方索引，详情/PDF直连受限；FCC页失败。明确保留未验证状态。

GitHub回读13个冻结PR头部，均与固定SHA一致、仍Draft且未合并。新提交应仅新增本目录文件；最终远端树逐字节/Git blob核验、main不变、Draft/fixedHEAD、Actions与执行回执回读记在PR正文和#223回执，避免文档包含自引用commit哈希。

本包只检查本地Markdown目标存在、UTF8/JSON、来源字段和文件身份；没有网页视觉测试或外部链接全面健康检查。价格与厂家声明不能因测试通过升级为实测。
