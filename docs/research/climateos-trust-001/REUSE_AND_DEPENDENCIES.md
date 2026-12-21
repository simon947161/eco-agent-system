# 复用与限定依赖审计

## 固定范围与真实增量

|对象|固定版本|复用/不重复|本轮增量|
|---|---|---|---|
|main|`9eb7577e145e76161f9f1cd8509348b19c2904cc`|Bondo Passport、账本、预算及人工审批状态概念；不改源码、不启动原运行器|限定密码检索、调用路径、字段差距|
|[#208](https://github.com/simon947161/eco-agent-system/issues/208) → [Draft #209](https://github.com/simon947161/eco-agent-system/pull/209)|`76d87f8c4a89881e3d3bf7101ff0f1d2d7f0c4e9`|直接调用原 `demo/evidence.mjs` 的 canonical/bytes、envelope/verifyEnvelope、append/checkpoint/verifyLog；不再实现签名链，不运行其能量演示|带版本的签名元数据、有效期/撤销时间、模拟外部时间锚、续签与 ML-DSA 库能力检查|
|[#238](https://github.com/simon947161/eco-agent-system/issues/238) → [Draft #239](https://github.com/simon947161/eco-agent-system/pull/239)|`a8309749d3c70235239cf02f7c6c02008e4fa56c`|B.md 的模型建议与独立规则分离，C.md 的精确版本交接；不重做架构论文、热学算例或附件系统|小型离线 fixture 对权限、预算、ACK、重复回执逐项断言|

两份参考 PR 均在接单时为 Draft、未合并。本轮是从 main 分出的独立研究包，**没有合并两份参考分支**。源模块不长期复制：准备时读取固定 Git 对象，仅置于忽略缓存；SHA-256 为 `5e86f6b6a5ed11a13da0681404555fa337051f0e27f16d4e8cd1a7334625ccc8`。

## 静态结果

`inventory.py` 对每个固定树使用 `git ls-tree` 与 `git grep -n -I -i -E`；命令非 0/1 则抛错，不能将检索错误报告成“没有”。检索正则、后缀集合、每条行号与选定文件 SHA-256 全部在 [inventory.json](inventory.json)。

|固定树|已跟踪路径|代码后缀路径|依赖清单命中|BN254/配对/PQC 实现关键词代码命中|
|---|---:|---:|---:|---:|
|main|591|155|0|0|
|PR209|629|160|0|0|
|PR239|601|156|0|0|

使用 token 边界，避免把 `repairing` 当作 `pairing`。该正则涵盖 BN254、alt_bn128、bn128、snarkjs、circom、groth16、plonk、pairing、liboqs、ML-DSA/KEM、SLH-DSA；不是所有密码实现的完备识别器。代码路径来自固定后缀，不包含任意二进制；三棵树并非所有历史分支。**没有直接 BN254 使用证据，不等于整个系统已证明不受影响。** 未搜索私有 v200、主机安装目录、浏览器凭据或外部服务，也没执行 SCA/CVE 扫描。

清单检索覆盖 package/lock、requirements/pyproject/poetry/uv/Pipfile/setup、Cargo、Go、Composer、Gemfile。没有命中意味着这些树未提供相应可复算依赖锁；不能据此认定“无第三方依赖”。QGIS/GDAL 等环境依赖与运行时传递依赖没有被完整审计。

## 路径、版本及用途

以下 main 路径均绑定上表 main SHA，PR 路径绑定对应 SHA；文件摘要在 inventory 的 `selected_sources`。

|源码/函数|依赖及实际用途|版本与边界|
|---|---|---|
|`cczps_lite/integration/bondo_passport_ledger.py`：`validate_passport`、`verify_ledger`、`append_ledger_event`|Python `hashlib.sha256`；静态字段与本地链顺序检查|stdlib；无签名发行者、外部见证、可信时间；没有运行真实账本|
|`cczps_lite/scientist_runtime/contracts.py`：`canonical_json`、`digest`、`stable_id`|JSON + SHA-256 标识/契约|其 JSON 规则与 PR209 窄 ASCII canonical **不同**，禁止直接互换字节哈希|
|`cczps_lite/scientist_runtime/runtime.py`：`decide_before_run`、`run`、`review`|人工批准→隔离结果→人工审查状态|审批标签是应用记录，不是已证明的 OAuth 身份；本轮只读|
|`cczps_lite/environmental_question_runtime/runtime.py`：`decide`、`run`、`review`|精确人工批准与回执；内容摘要|没有启动既有科学/环境运行器|
|`cczps_lite/engine/budget_guard.py`：`classify_budget_status`、`derive_budget_guard`|分级成本/调用数的预执行提示|不是实际计费；输入默认/转换语义不同于本轮 strict fixture，不作为生产授权器|
|PR209 `docs/research/web3-trust-001/demo/evidence.mjs`|Node `node:crypto` SHA-256、原生 Ed25519、两枚公开 RFC8032 测试种子|固定源码；测试种子不可作真实密钥；canonical 非 JCS|
|本包 `defensive.mjs` → 上述 PR209 模块|继承签名/链实现，在其外层加 fixture 策略|未修改既有模块；没有新数据库、服务、任务调度或连接器|
|本包 `checks.mjs` → `node:crypto`|临时 ML-DSA-65 生成、签名、验签|Node 24.18.0 / OpenSSL 3.5.7；`getFips()=0`；密钥只在内存；非 CMVP/FIPS 认证验证|

实际 Python 为 3.14.6，SSL 报告 OpenSSL 3.5.7；版本信息是复跑条件，不是安全背书。运行工具不安装库、不持久化密钥、不测 KEM/SLH-DSA/ZKP 的正确性或性能。Git 工作流依赖 `actions/checkout@v4`、`actions/setup-python@v5` 等标签属于现有 CI 配置，不是本包锁定或审计过的供应链。

## 尚未解决

完整 SBOM、构建可复现性、传递依赖来源、生产密钥保管、库验证证书、外部时间权威、持久幂等/原子事务及独立验证者均未完成。本包不是对现有平台作渗透或安全评估；这些缺口只决定后续 HOLD，不触发任何真实连接或自动修复。
