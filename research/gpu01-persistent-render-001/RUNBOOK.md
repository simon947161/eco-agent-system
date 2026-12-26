# Living Earth · 第二轮 / Orbit

Windows 原生隔离实验。用户交付目录为 research/gpu01-persistent-render-001/local，所有私人导出、设备清单、原地图、预览、帧和视频均留在本机。

## 查看成果

打开 local/Living_Earth_Daylight_Upgrade_R2.html。首屏是轨道视角。选择澳洲、东亚或印度洋，拖动旋转、滚轮缩放、单击查看经纬度，时间条调节示意光照。可切换云层、大气、经纬网及中英文。返回日照样本后，原版 React 页面继续管理自身状态。◉ Orbit 再次进入。地图来源按钮提供原版署名。单独打开 earth-v2.html 没有地图数据。earth.html 为首轮合成地形，保留作历史对照。

升级不引入 #280、#282、P3 或任何新的科学计算。地形来自私人设计包，着色、云量和固定倾角照明仅作视觉示意。图像不能用于天气、日出或能量测算。

## 审查

在本目录使用 Python 3.14 / Windows，PowerShell 示例

    python engine.py plan
    python engine.py status
    python -m unittest -v

原时限结束后，单元测试会在临时目录中使用仅允许 fixture 的测试时钟。正式引擎和一小时测试使用真实时间。

在已有完整本地成果的副本可运行以下只读检查。没有原件时应看到 NOT_RUN 和非零退出状态。

    python engine.py verify
    python check_upgrade.py "$HOME/Downloads"

每次运行验证依次检查配置与源代码指纹、依赖、文件摘要、PNG 格式与压缩数据、输出唯一性。电影节点读取前审核 120 个依赖的实际哈希，编码后让 Chrome 完整播放并检查尺寸、时长和总帧数。后续 verify 检查 MP4 标识与完整文件摘要，不重播。资源日志列为 Unix 秒、阶段、摄氏度、GPU 瓦、已用 MiB、GPU 利用率百分比、可用系统内存字节、硬件热降频。采样不代表瞬时峰值或整机电量。

## 运行设计

旧 HEAD 和旧 local 不作为恢复输入。第二轮从独立目录开始。一个 Windows 字节锁串行化同一路径下的操作。临时 Chrome 进程先进入 Windows Job Object 再启动，父进程异常退出会关闭该组。只有 Python 固定调用的 fixture、webgl、movie 三类执行器。最大两次尝试，退避一秒。丢失的上游不能判定为成功。stop 和 pause 设置 STOP，resume 只在有效期且未封存时清除 STOP。seal 在持锁状态下创建本地终止记录，复核用固定 HEAD 另带 R2_SEALED.json。没有解封命令。文件系统的管理员仍然可以修改源码或删除文件，这不是对恶意管理员的保护。

本轮流程为单工作树独占的 soak.py、既有 Jarvis 面板导出、Kitty 本机策略审核、一次性 request.json、人工启动 engine.py、mission.py 生成结果回执、seal。WebGL 和影片均须通过同轮检查。公网服务、系统任务、远程派单均未启用。人工分配的主动 Codex 时限以整段墙钟保守核算，执行器只强制墙钟与资源阈值。独立验收不得执行上述写入流程、恢复任务或重发事件。

原始主机画面在 Git 中不可用。无素材时可复核测试、源码及脱敏记录，不能凭清单独立确认本机帧。时间窗外的任务必须另行授权。
