---
title: "燃料电池冷启动复现札记（四）· 物性溯源与恒流加载协议的坑"
slug: pemfc-cold-start-part4-properties-protocol
date: 2026-12-26T21:00:00+08:00
lastmod: 2026-12-29T21:00:00+08:00
description: "离散定型后补物性和加载协议的账。动力学参数从作者博士论文补齐并到 2009 年三维模型逐值核对，蒸气压指数与潜热两处硬伤换成有出处的数据，热模型从相焓出发重记账，式(11) 的 λ=2 跳变从账面问题升级成求解器锁死事故，最后用加载协议解决零反应物初值与恒流边界的冲突。"
cover: "/posts/pemfc-cold-start-part4-properties-protocol/pemfc-cold-start-properties-protocol.jpg"
categories: ["电化学仿真与优化"]
tags: ["燃料电池", "冷启动", "PEMFC", "论文复现", "数值实现", "物性参数"]
series: ["燃料电池冷启动复现札记"]
draft: false
toc: true
math: true
---

网格和离散定型后，跑通之前还差物性关联与恒流加载协议。这部分工作里最耗精力的不是把经验公式敲进代码，而是参数溯源——同一个符号在 2019 年论文、作者博士论文和更早的 2009 年三维模型里常有不同的写法或单位注释。同时，第一篇里记下的式(11) 在 $\lambda=2$ 处的跳变，也在真实跑图 5 时直接触发了一次刚性求解器锁死。

{{< series name="燃料电池冷启动复现札记" >}}

## 一、动力学参数溯源

Huo 2019 的表 1 至表 5 没给两极的 $J_{\rm ref}$、$C_{i,\rm ref}$、浓度级数和温度系数。补齐路径是先查作者博士论文（Jiao, 2011），再核到 Jiao 与 Li 2009 年发表在 *Electrochimica Acta*（54 卷 6876 页）上的三维冷启动模型。后者 Table 5 给出的动力学数值与复现输入逐值一致：

| 参数 | 取值 | 来源与备注 |
|---|---|---|
| $J_{0,a}(353.15\ \mathrm K)$ | $10^9\ \mathrm{A/m^3}$ | 博士论文附录 p.132；Jiao 2009 Table 5 |
| $J_{0,c}(353.15\ \mathrm K)$ | $10^4\ \mathrm{A/m^3}$ | 同上，与有效反应面积解释绑定 |
| 温度系数 $b_a,b_c$ | $1400,\ 7900\ \mathrm{K}$ | 博士论文 p.76、132；$J_0=J_{0,r}\exp[-b(1/T-1/353.15)]$ |
| 浓度指数 $\gamma_a,\gamma_c$ | $0.5,\ 1$ | 博士论文附录 p.126 |
| $C_{\rm H_2,ref},C_{\rm O_2,ref}$ | $40,\ 40\ \mathrm{mol/m^3}$ | S+A：附录单位注释有歧义，本项目显式取 mol 基准 |
| 转移系数 $\alpha$ | $0.5$ | 论文表 3（P） |
| 膜电导率 | $(0.5139\lambda_n-0.326)\exp[1268(1/303.15-1/T)]\ \mathrm{S/m}$ | 博士论文 p.60，低温外推存在不确定性 |
| CL 质子电导率 | $\omega^{1.5}\sigma_H$ | 博士论文 p.75 |
| 电子电导率 | BP $20000$、其余多孔层 $300\ \mathrm{S/m}$ | P；按已有效化数值解释（A） |

把这层出处核实清楚，第六篇分析初始电压比实验高约 $0.35\ \mathrm{V}$ 时就能直接排除“参数抄错”。

这里有两处裁决提前写死。一是参考浓度基准：博士论文附录注释写着 $\mathrm{mol/m^3}$，同表分子量却按 $\mathrm{kg/kmol}$ 印，自相矛盾。代码中显式固定为 $\mathrm{mol/m^3}$ 并标 `S+A`——第六篇会验证，保持 $J_{\rm ref}$ 不变只把 $C_{\rm ref}$ 从 $40$ 改成 $40000\ \mathrm{mol/m^3}$ 是改动力学参数，不能拿单位歧义当借口。二是膜电导率适用域：含水量过低时 $(0.5139\lambda_n-0.326)$ 会变负，首版把合法区间定为 $0.7<\lambda_n\le 25$（A），越界直接终止有效预测，不截断成小正数。

## 二、蒸气压修正与相焓能量体系

第一篇审计记录的两处印刷硬伤按下面的方案替换。

**饱和蒸气压。** 表 3 多项式二次项系数印作 $10^5$，对照博士论文 p.61 改为 $10^{-5}$。修正后 $-20\ ^\circ\mathrm{C}$ 的饱和蒸气压为 $157.6977\ \mathrm{Pa}$，对应饱和浓度 $0.07492\ \mathrm{mol/m^3}$。首版凝结和凝华共用这一饱和压（标 A），这是工程近似而非严格区分冰面与过冷液面的全相平衡。

**相焓能量体系。** 表 5 的潜热数值存在量级排版错误，代码里不再单独查潜热表，而是从相焓出发重新记账：

$$
h_n=h_l=M_wc_l\vartheta,\qquad
h_v=M_w(c_v\vartheta+L_{v,r}),\qquad
h_f=h_i=M_w(c_i\vartheta-L_{f,r}),
$$

其中 $\vartheta=T-T_r$、$T_r=298\ \mathrm{K}$；比热 $c_l=4182$、$c_v=2014$、$c_i=2050\ \mathrm{J/(kg\,K)}$ 取自博士论文表 5.4；$L_{f,r}=333600+(c_l-c_i)(T_r-273.15)$、$L_{v,r}=3170700-2438.5T_r\ \mathrm{J/kg}$。这样自然满足 $L_{\rm sub}=L_{\rm vap}+L_{\rm fus}$。

积分状态变量也换成单位体积总能量库存，而不是直接积分温度：

$$
e=C_{\rm dry}(T-T_r)+\sum_k q_k h_k(T).
$$

每步从 $(e, q_k)$ 反算温度 $T$。内部相变只改变库存的相归属，潜热通过相焓差自动反映在温度上，$de/dt$ 里不需要再写显式潜热源，省掉了“潜热漏算或加两次”的风险。

可逆电势同样挂在这条热力学链上，由反应焓变与熵变推导，替换原文式(2)的线性温度项：

$$
\Delta H(T)=\Delta H_r+\Delta c_p(T-T_r),\qquad
\Delta S(T)=\Delta S_r+\Delta c_p\ln(T/T_r),
$$

$$
E^0(T)=-\frac{\Delta H(T)-T\Delta S(T)}{2F},
$$

参考点取 $E_r^0=1.23\ \mathrm{V}$、$\Delta S_r=-163.110\ \mathrm{J/(mol\,K)}$。在 $253.15\ \mathrm{K}$ 下它与原文线性项只差 $1.868\ \mathrm{mV}$，影响很小，但可逆热、反应焓与平衡电势在全温区里保持一致。

热源实现里也踩过两次坑。一是旧代码把半单元面欧姆耗散（面积功率）直接当体积热源塞进了方程，修复后的单元欧姆体积热源为：

$$
q_{\Omega,i}=\frac{i_{i-1/2}^2+i_{i+1/2}^2}{2\sigma_i},\qquad [q_\Omega]=\mathrm{W/m^3},
$$

总功率按 $\sum_i q_{\Omega,i}\Delta x_i$ 积分回算；用离散电路功率恒等式核对，四个代表性运行初、中、末态的最大残差低于 $8.3\times10^{-10}\ \mathrm{W/m^2}$。二是外部储库的物种焓交换必须严格留在物质域（GDL）边界上，不能把离开电池的蒸气焓反向加到流道等效热层里。修完这两处，图 4 热耦合 $70\ \mathrm{s}$ 的水量账本残差为 $4.75\times10^{-15}\ \mathrm{mol/m^2}$，能量账本相对残差为 $9.42\times10^{-15}$。

顺带一提，测试“有序平衡 + 热耦合”组合时发现能量-温度反算不单调：固定总水量下存在能量差不到 $10^{-6}\ \mathrm{J/m^3}$、温差不到 $10^{-3}\ \mathrm{K}$ 但蒸气库存一个为零一个非零的两个状态。生产入口已经直接拒绝该组合，有序平衡只用于等温对照。

## 三、容量延拓、门控与供体保护

从 $-20\ ^\circ\mathrm{C}$ 升温跨过冰点需要补齐三处关联延拓：

- **高温膜水容量**：式(13) 的 $\lambda_{\rm sat}(T)$ 只定义到 $273.15\ \mathrm{K}$，以上原文只写了个不等式。代码中低温取 $\lambda_{\rm cap}=\min(\lambda_{\rm sat}, 16.8)$、高温取 $16.8$（取自表 3 高活度支 $a=3$ 端点的取值，连续化后为 $16.803$），标 A。
- **水活度连续化**：$a\le 1$ 沿用表 3 多项式，$1<a\le 3$ 改用 $14.003+1.4(a-1)$ 消除 $a=1$ 处的 $0.003$ 跳跃；$a>3$ 直接报越界，不截断。
- **孔隙相变温度门控**：用半宽 $\delta T=0.05\ \mathrm{K}$（纯数值参数 N，对照 $0.025/0.1\ \mathrm{K}$）平滑冰点附近的冻结/融化开关：
  $$
  f_-=\min\left(1,\left[\frac{T_f-T}{\delta T}\right]_+\right),\qquad
  f_+=\min\left(1,\left[\frac{T-T_f}{\delta T}\right]_+\right).
  $$
  门控只作用于孔隙冰相变，膜内冻结仍由式(13)独立控制。

六条相变边全部拆成正逆两支，各自乘供体保护因子 $\psi(q_d)=q_d/(q_d+q_\epsilon)$（$q_\epsilon=10^{-8}q_{\rm ref}$），供体为零时消耗速率严格归零，从源头避免扣成负库存。

## 四、式(11) 的 $\lambda=2$ 跳变引发的求解器锁死

第一篇审计式(11) 时就发现，第一段（$\lambda\le 2$）漏了温度因子，导致 $253.15\ \mathrm{K}$ 下跨过 $\lambda=2$ 时扩散率从 $2.69266\times10^{-10}$ 骤降 $14.94$ 倍至约 $1.80259\times10^{-11}\ \mathrm{m^2/s}$。当时决定先按原式保留；真跑起图 5 等温工况，问题立刻爆发：

- BDF 在 $18.3971334\ \mathrm{s}$ 处步长下溢停止，最后有效状态中阳极 CL 某个控制体的含水量正好是 `2.0000000000000004`；
- 换 Radau 连续跑了 54 分钟，CPU 全耗在有限差分 Jacobian、完整电势求解和稀疏 LU 分解上，物理时间几乎原地踏步。

用单变量探针查局部导数，$\lambda=2-10^{-8}$ 处为 $+0.0112529\ \mathrm{s^{-1}}$，$\lambda=2+10^{-8}$ 处为 $-0.0102387\ \mathrm{s^{-1}}$。两侧导数都把状态往回推，使 $\lambda=2$ 成了吸引型切换面——常规时间积分器根本跨不过去。

修复方法是在 $\lambda=2\pm0.10$ 区间内用五次 smootherstep 做 $C^2$ 连续连接（端点一阶、二阶导数为零，区间外逐点恢复原式）。修完后，图 5 等温 BDF 只用 $30.15\ \mathrm{s}$ 墙钟时间就跑完了 $90\ \mathrm{s}$ 物理时间；Radau 用时 $43.72\ \mathrm{s}$，与 BDF 的全轨迹电压最大差约 $69.2\ \mathrm{nV}$、最大冰饱和度差 $3.51\times10^{-7}$。把半宽收紧到 $0.05$，末端电压差仅 $1.76\ \mathrm{\mu V}$（全轨迹最大差 $63.9\ \mathrm{\mu V}$），末端最大冰饱和度差 $0.000377$（全轨迹最大差 $0.000447$），变动最大的液水峰值全轨迹相对差约 $0.99\%$（绝对差 $1.16\times10^{-4}$）。

为了保证可审计性，逐字模式 `paper_literal` 在代码里作为独立选项保留；默认模式 `paper_c2_regularized` 及半宽参数都会写进解析配置和每次运行的清单。

## 五、恒流加载协议与边界

最后落地第一篇留下的初始加载与边界约定：

- **预就绪反应物**：原文假设初始蒸气为零，但恒流加载要求反应物存在。协议定义 $t=0$ 时反应气体按干储库浓度就绪（阳极 $C_{\rm H_2}=p_0/RT$、阴极 $C_{\rm O_2}=0.21p_0/RT$、$C_v=0$），$T=T_\infty=253.15\ \mathrm{K}$，不模拟供气置换过程。
- **静态电流延拓**：求解 $t=0$ 的非线性电势方程时，内部按 $0.1I\to 0.25I\to 0.5I\to I$ 延拓加载。它不推进物理时间，输出曲线上不存在“电流爬坡”。
- **边界条件**：两侧 CL/膜界面气体、蒸气、液水均设零通量；GDL 外侧液水面按干储库单向外排（$p_l=p_0$，只出不进）；阳极外侧 BP 固定 $\phi_s=0$，阴极外侧 BP 给定电流密度 $I$；热边界取 Robin 对流条件 $q_{\rm out}=H(T_s-T_\infty)$（$H=100\ \mathrm{W/(m^2\,K)}$），用半单元导热阻与 $1/H$ 串联求表面温度，接触热阻首版设零（A）。
- **气相近似监控**：模型按独立 Fick 扩散、忽略对流，为此补了氮气无源输运方程，用诊断总压 $p_{\rm diag}=RT\sum C_k$ 监测假设有效性。任一多孔控制体的 $|p_{\rm diag}-p_0|/p_0$ 超过 $5\%$（A）即触发压力适用域事件并终止有效预测。这种越界与论文里的物理电压停机是两回事，报告里严格分开。

## 六、下一篇

物性溯源、相焓记账、$\lambda=2$ 连续化和加载协议到这里全部落地。下一篇（五）整理工程侧：36 个公式与 5 张参数表到代码模块的完整对照表、保证历史结果可核验的清单与哈希框架，以及求解器外围遇到的三个隐蔽数值坑。

## 来源

1. Huo S, Jiao K, Park J W. On the water transport behavior and phase transition mechanisms in cold start operation of PEM fuel cell. *Applied Energy*, 2019, 233-234: 776-788. [doi.org/10.1016/j.apenergy.2018.10.068](https://doi.org/10.1016/j.apenergy.2018.10.068)
2. Jiao K. *Experimental and Modelling Studies of Cold Start Processes in Proton Exchange Membrane Fuel Cells*. PhD thesis, University of Waterloo, 2011. [大学资料库](https://uwspace.uwaterloo.ca/items/ac215c7e-3326-4b18-8056-8d0602cc7527)
3. Jiao K, Li X. Three-dimensional multiphase modeling of cold start processes in polymer electrolyte membrane fuel cells. *Electrochimica Acta*, 2009, 54(27): 6876-6891. [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0013468609009013)
4. Tajiri K, Wang Y, Tabuchi Y, et al. Effects of operating and design parameters on PEFC cold start. *Journal of Power Sources*, 2007, 165: 279-286. [作者机构全文](https://ecec.me.psu.edu/Pubs/2007-Tajiri-JPS.pdf)
