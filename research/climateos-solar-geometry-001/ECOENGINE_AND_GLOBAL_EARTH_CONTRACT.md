# ClimateOS Global Earth 与 EcoEngine 共享接口建议

## 只读架构审查

main 5b595995bd49403b403b420ef7e26fa664353e89。已检查 AGENTS、README、ROADMAP、CONTRIBUTING、docs/project-principles 与下列边界。

- schemas/climateos_v2/time_bounded_environmental_answer.schema.json 和 docs/architecture/climateos_v2_review/06* 要求 place、assessment_period、issued_at、证据和结论层级。可沿用时空追溯约定。单帧 UTC 不能替代签发、有效期或证据成熟度。
- 同目录 09_GOOGLE_EARTH_VISUAL_REFERENCE_PROTOCOL* 将 Google Earth 限于人工参考。main 文件树未定位 Global Earth 渲染器、地球仪坐标轴契约或共享天文内核。此处定义独立坐标，不推断外部项目实现。
- docs/03_RUNTIME_LAYER/ECOENGINE_RUNTIME_ARCHITECTURE.md 描述天气驱动。cczps_lite/integration/ecoengine_v192b_adapter.py 读取情景输出，cczps_lite/engine/forcing_layer.py 与 FORCING_LAYER.md 解释扰动候选。可复用本地 JSON 交换方式。大气顶通量不可直接写入观测、地表短波或候选归因字段。未发现可直接复用的日照计算入口。

## earth-sun/1.0

CLI 输入依次为 latitude、longitude、一个或多个 ISO-8601 时刻，建议 Z，明确偏移表示绝对时刻。禁止无时区瞬间。墙钟须先用 local_utc(datetime(...), IANA名称, fold) 转换，跳时拒绝，重复时指定 0 或 1。可选 --day YYYY-MM-DD 与 --zone IANA 必须成对，按当地日期独立计算。纬度北正 [−90,90]、经度东正 [−180,180]，+180 归 −180，非法值报错。角度均为度。版本不兼容须拒绝。完整结构见 schema.json。

- frames 每项用 utc 锁定一个时刻。declination_deg 为赤纬，equation_min 为真太阳时减平太阳时（分钟）。subsolar_deg 顺序为纬、经。distance_au 为日地距离，normal_toa_w_m2 为垂直光束面的辐照度。
- 地球用单位球，输入作为球面法线纬度，球上地理和地心纬度相同。不转换为椭球地心纬度。右手地固轴 X 穿赤道零经线，Y 穿赤道东经 90°，Z 朝北极。n=(cosφ cosλ,cosφ sinλ,sinφ)。sun_ecef 指向太阳，入射光传播方向取负。
- Global Earth 每帧共享 s=sun_ecef。片元与点位统一计算 μ=n·s。正亮、负暗、零为大圆，因 n 和 −n 等面积配对故各半。双精度 phase 将 |μ|≤1e−14 标为 boundary。terminator 按 10° 环向采样，末尾连回首点，使用单位球大圆插值，平面地图跨换日线须拆段。edge 按固定赤纬下自转导致的 μ 增减标 dawn/dusk，极值处 tangent，不作为当地事件预报。相机只能同时变换 n 与 s，避免阴影随视角漂移。点击经纬度调用 point(同帧, lat, lon)。
- point 含高度 altitude_deg、天顶角 zenith_deg、北起顺时针 azimuth_deg、地方真太阳时 solar_hours。极点或水平投影模长小于 1e−12 时方位 null，azimuth_status=undefined。几何日为 day，地平线以下依次按 ≥−6°、≥−12°、≥−18°、更低分 civil、nautical、astronomical、night，作为独立显示层。
- daily 用同一地点，start_utc 和 seconds 限定民用日。events 按 UTC 排序，含 rise/set、当地带偏移时刻及 UTC 日期相对当地日期的天数差。normal 为先升后落，cross_boundary 为单次、逆序或多次，polar_day / polar_night 表示整日高于或低于视阈值，空列表。daylight_s 按阈值分段累计。极昼判定不保证全日 μ>0。
- EcoEngine 可按版本、UTC、地点缓存 toa_w_m2，按日期、时区、tzdata 版本及 step_s 另存 toa_mj_m2。真实地表短波、坡面阴影、气温、热风、ET 和气候响应还需云、大气、DEM、植被、热惯性等输入与独立验证。此提案未向任一消费端接线。
