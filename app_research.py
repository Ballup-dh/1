# app_jinwang_real.py

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# =====================================
# 页面设置
# =====================================
st.set_page_config(
    page_title="金王台区仿真平台",
    page_icon="⚡",
    layout="wide"
)

# =====================================
# 样式
# =====================================
st.markdown("""
<style>
.main{ background:#eef4fb; }
.block-container{ padding-top:1rem; }
.top{ background:linear-gradient(90deg,#005bac,#1e88e5);
padding:18px;border-radius:14px;color:white;}
.card{ background:white;padding:14px;border-radius:14px;
box-shadow:0 4px 12px rgba(0,0,0,0.08);margin-bottom:10px;}
.label{ font-size:14px;color:#64748b; }
.value{ font-size:28px;font-weight:700; }
</style>
""", unsafe_allow_html=True)

# =====================================
# 标题
# =====================================
st.markdown("""
<div class="top">
<h1>⚡ 金王台区数字孪生平台</h1>
<p>低电压分析｜光伏返送监测｜储能治理预留接口</p>
</div>
""", unsafe_allow_html=True)

# =====================================
# 时间轴
# =====================================
T = 96
t_sel = st.slider("⏱ 时间（15min）", 0, T-1, 48)
st.write(f"当前时间：{t_sel//4:02d}:{(t_sel%4)*15:02d}")

# =====================================
# 负荷
# =====================================
P_load_96 = np.array([
6.5,6.3,6.2,6.0,5.8,5.5,5.3,5.0,
4.8,4.6,4.5,4.4,4.3,4.2,4.1,4.0,
3.9,3.8,3.7,3.6,3.5,3.5,3.6,3.8,
4.2,4.8,5.5,6.2,7.0,7.8,8.5,9.0,
9.2,9.0,8.6,8.2,7.8,7.5,7.2,7.0,
6.8,6.6,6.5,6.4,6.3,6.2,6.1,6.0,
6.2,6.5,7.0,7.8,8.5,9.2,9.5,9.3,
8.8,8.0,7.2,6.5,6.0,5.6,5.3,5.0,
4.8,4.6,4.5,4.4,4.3,4.2,4.1,4.0,
4.0,4.1,4.3,4.6,5.0,5.5,6.0,6.3,
6.5,6.6,6.7,6.6,6.4,6.2,6.0,5.8,
5.6,5.5,5.4,5.3,5.2,5.1,5.0,4.9
])

# =====================================
# 光伏
# =====================================
P_pv_96 = np.array([
0,0,0,0,0,0,0,0,
0,0,0,0,0,0,0,0,
0,0,0,0,0,0,0,0,
0,0,0,0,0,0,1,2,
3,5,7,9,12,15,18,20,
22,24,26,28,30,32,33,34,
35,35,34,33,32,30,28,26,
24,22,20,18,15,12,9,7,
5,3,2,1,0,0,0,0,
0,0,0,0,0,0,0,0,
0,0,0,0,0,0,0,0,
0,0,0,0,0,0,0,0
])

P_load = P_load_96[t_sel]
P_pv = P_pv_96[t_sel]

# =====================================
# 14节点
# =====================================
n = 14

load_profile = np.linspace(1.25, 0.75, n)
pv_profile = np.linspace(0.6, 1.0, n)

P_load_nodes = P_load * load_profile
P_pv_nodes = P_pv * pv_profile

# =====================================
# ⭐⭐⭐升级潮流模型（核心）
# =====================================
def calc_voltage_real(P_load, P_pv):

    V0 = 220
    V = np.zeros(len(P_load))
    V[0] = V0

    # 每段线路阻抗（更真实：逐段累积）
    R_line = 0.035
    X_factor = 0.01  # 简化无功影响

    for i in range(1, len(P_load)):

        # ✅ 净功率（关键：允许反向潮流）
        P_net = P_load[i] - P_pv[i]

        # ⚡ 反送电（关键升级点）
        # P_net < 0 → 电压抬升
        power_flow_effect = R_line * P_net * 8

        # 🌐 累计线路效应（越往后越敏感）
        depth_factor = 1 + i * 0.06

        # ⚡ 电压变化
        dV = power_flow_effect * depth_factor

        # 👉 电压更新（允许升高）
        V[i] = V[i-1] - dV

        # ⚠️ 电压物理边界约束（避免爆炸）
        V[i] = np.clip(V[i], 180, 260)

    return V

V = calc_voltage_real(P_load_nodes, P_pv_nodes)

# =====================================
# 电压分类
# =====================================
def voltage_color(v):
    if v < 198:
        return "red"
    elif v < 210:
        return "orange"
    elif v <= 235.4:
        return "#2563eb"
    else:
        return "purple"

# =====================================
# UI布局
# =====================================
left, right = st.columns([2.5,1])

# =====================================
# 左侧图
# =====================================
with left:

    st.subheader("🏘️ 金王#1台区物理模型")

    fig = go.Figure()

    x = list(range(n))
    y = [0]*n

    for i in range(n-1):
        fig.add_shape(
            type="line",
            x0=x[i], y0=0,
            x1=x[i+1], y1=0,
            line=dict(width=4, color="#2563eb")
        )

    colors = [voltage_color(v) for v in V]

    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="markers+text",
        marker=dict(size=16, color=colors,
                    line=dict(width=2, color="white")),
        text=[f"{v:.1f}V" for v in V],
        textposition="top center"
    ))

    fig.add_annotation(
        x=-1.1, y=0,
        text="⚡🔌 公变 300kVA / 0.4kV",
        showarrow=False,
        font=dict(size=15)
    )

    users = [
        (2,-1.0,"🏠","普通居民"),
        (4,1.0,"🏠","普通居民"),
        (4,-1.0,"☀️🏠","徐成友\n29.98kW"),
        (5,-1.0,"☀️🏠","段艳红\n27kW"),
        (9,1.3,"☀️🏠","宜泰\n24.6kW"),
        (10,1.3,"☀️🏠","李峰\n66.96kW"),
        (11,1.3,"☀️🏠","李峰\n66.96kW"),
        (12,0.9,"☀️🏠","李艳兵\n9.10kW"),
        (13,0.5,"☀️🏠","徐操\n9.81kW"),
    ]

    for xx, yy, icon, name in users:

        fig.add_shape(
            type="line",
            x0=xx, y0=0,
            x1=xx, y1=yy*0.72,
            line=dict(width=2, color="#2563eb")
        )

        fig.add_annotation(x=xx, y=yy, text=icon,
                           showarrow=False, font=dict(size=26))

        fig.add_annotation(x=xx, y=yy + (0.3 if yy > 0 else -0.4),
                           text=name, showarrow=False,
                           font=dict(size=11))

    fig.update_layout(
        height=560,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        plot_bgcolor="white",
        margin=dict(l=20,r=20,t=20,b=20)
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================
# 右侧
# =====================================
with right:

    st.subheader("📊 实时指标")

    def card(a,b):
        st.markdown(f"""
        <div class="card">
        <div class="label">{a}</div>
        <div class="value">{b}</div>
        </div>
        """, unsafe_allow_html=True)

    card("当前负荷", f"{P_load:.2f} kW")
    card("光伏出力", f"{P_pv:.2f} kW")

    card("最低电压", f"{np.min(V):.2f} V")
    card("最高电压", f"{np.max(V):.2f} V")

    if np.min(V) < 198:
        card("状态","⚠️ 低电压")
    elif np.max(V) > 235.4:
        card("状态","⚠️ 光伏返送")
    else:
        card("状态","✅ 正常运行")

# =====================================
# 曲线
# =====================================
st.subheader("📈 电压分布")

fig2 = go.Figure()

fig2.add_trace(go.Scatter(
    x=list(range(n)),
    y=V,
    mode="lines+markers"
))

fig2.add_hline(y=198, line_dash="dash", line_color="red")
fig2.add_hline(y=235.4, line_dash="dash", line_color="orange")

st.plotly_chart(fig2, use_container_width=True)
