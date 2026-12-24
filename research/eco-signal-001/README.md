# ECO-SIGNAL-001 • 离线研究

从本目录运行 Python 3.14 标准库，无安装，无传感器。先看 [中文简报](BRIEF_ZH.md)、[准入表](SOURCE_REGISTER.md)、[复核入口](HANDOFF_TO_CHATGPT.md)。

```sh
python -B dog.py events.json 5
python -B eco.py
python -B -m unittest -v
```

## DogSignal Assist

复制 events.json 到仓库外本地目录，保留原始 events，按时间顺序向 reviews 追加人工更正。例如追加下行，将 b 撤回待定，再以副本路径运行 dog.py，使用 > 将 JSON 保存到另一文件。原始置信度不随复核更新，缺省 null，未校准。日志可编辑，无防篡改保证。

```json
{"id":"b","label":"unknown","context":"unknown","note":"insufficient evidence"}
```

一个文件代表一段连续观察，最长 31 天，有缺测则拆开。from/until、start/end 需 ISO 带偏移，左闭右开。按 UTC 零点切分，跨日片段分别计数。id 为非空字符串，同 ID 同内容去重，冲突或缺关键字段报错，不同 ID 相交时保留各次事件。label 仅 bark 计入，other 排除，candidate 和 unknown 弃判。context 只写可见场景，note 可列备选解释。confidence 可空或 0–1，绝不自动放行。

按起点排序，相邻间隙 ≤ 参数秒数归一段，段跨度含间隙，分钟数只算区间并集。频率为每观察小时事件数，短窗不外推。no_accepted_bark 是没有确认事件的区间，可能有漏检或待核事件，不能断言安静。示例一分钟内 2 次，1 段跨度 20 秒，净 15 秒。此处没有声学检测、情绪或危险诊断、语言翻译、法定噪声判断。

## 人与动物

先在安全距离检查福利、环境和可能刺激，遵守已有照护流程。请照护者咨询兽医，必要时转介合资格奖励式行为专业人士。参考 [NSW EPA](https://www.epa.nsw.gov.au/Your-environment/Noise/neighbourhood-noise/dealing-with-barking-dogs) 与 [RSPCA](https://kb.rspca.org.au/categories/companion-animals/dogs/behaviour/my-dog-is-barking-excessively-what-should-i-do)。禁止电击、超声、惩罚、刺激性或野生动物回放、自动止吠、无人监管互动、执法和主人评分。只用本地无身份记录，禁止人声、地址、雇主数据、上传、麦克风或产品接入。公开样例仅模拟。
