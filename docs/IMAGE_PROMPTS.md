# 科研示意图资产说明

首页主视觉、策展项目封面、子项目封面和待策展兜底图均以 3:2 横图原图保存在 `assets/images/`，长边不小于 1200 px，格式为 PNG 或 JPEG，扩展名必须与文件内容一致。首批由 Codex `imagegen` 生成，后续封面可换用其他图像模型（如 Gemini），但必须遵守下述统一风格约束。Hugo 构建时自动生成 WebP 展示版本；网页只引用这些仓库内的静态资产，不在访问时请求外部图床或生成服务。

## 统一风格约束

- 画幅：3:2 横图，网页使用 `object-fit: contain` 完整展示，不裁切科研构图。
- 视觉：高水平学术期刊图版与工业工程可视化的结合。
- 色彩：纸白、冷灰、墨蓝、工程蓝、场分布青和克制铜橙。
- 内容：科学对象居中并保留安全边距；不生成可读文字、Logo、水印、界面面板或通用科幻背景。

## 资产主题

| 文件 | 科研对象 |
| --- | --- |
| `assets/images/lab-hero.png` | 磷酸铁锂方形电芯剖面、颗粒电极、隔膜、离子通量、温度场与浓度场 |
| `assets/images/projects/pemfrost.jpg` | 等距多层膜电极剖面（双极板流道、纤维扩散层、结冰催化层与膜）、放大过渡到半透明立方体内的冰堵孔网络与活性位点、跨尺度双向耦合箭头 |
| `assets/images/projects/batteryoptimization-nsga-ii.png` | 多目标电池设计、Pareto 前沿、代理响应面与约束平面 |
| `assets/images/projects/electrodereconstruction-matlab.png` | 多相多孔电极的体素重构与微结构体积 |
| `assets/images/projects/pore-network-model-application.png` | 孔体、孔喉、扩散和反应路径 |
| `assets/images/projects/cnn-for-battery-soh.png` | 早期循环信号、三通道张量、卷积特征图与健康轨迹 |
| `assets/images/projects/batteryaging-matlab.png` | SEI、生物质颗粒裂纹、锂库存损失与容量衰减 |
| `assets/images/projects/nature-energy2019.png` | 早期循环曲线、方差特征与寿命分布复现 |
| `assets/images/projects/paper-reproduce.png` | 论文、数据、计算网格和结果对齐验证流程 |
| `assets/images/projects/paper-reproduce-te-method.png` | 手绘工程插画：圆柱电池剖面、三种验证协议并排对比的充电曲线束与残差散点 |
| `assets/images/projects/paper-reproduce-trsim.png` | 手绘工程插画：六电池模组热失控由触发电芯向邻侧传播、等温线面板与逐电池温升峰 |
| `assets/images/projects/paper-reproduce-pemfc-cold-start.png` | 手绘工程插画：膜电极多层展开剖面、水滴与冰晶跨层输运、贯穿的电流线 |
| `assets/images/projects/ml-dev.png` | 科研数据、特征处理、训练、验证与实验部署链路 |
| `assets/images/projects/django-ml-platform.png` | 数据面板与预处理模块、服务器机架、四类模型立方体、评估图表与对比面板 |
| `assets/images/projects/bathot.jpg` | 方形电芯与环绕的信息卡片云、评分漏斗、事件簇与双日报板 |
| `assets/images/projects/project-fallback.png` | 未策展科研仓库的通用工程对象与测量场 |

更新图片时，保持相同构图、色彩和禁止项；生成后复制到上述稳定路径，不直接引用生成目录。
