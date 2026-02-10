"""
配置常量文件
包含所有几何参数、动画参数、样式参数等
"""
import numpy as np

# ========== 画布配置 ==========
FRAME_WIDTH = 14.4
FRAME_HEIGHT = 8.1

# ========== 几何参数 ==========
RADIUS = 3.0  # 半径 R
B_POINT_X = 2.0  # B点x坐标
B_POINT_Y = -1.0  # B点y坐标

# ========== 动画参数 ==========
H_START = 0.0  # h起始值
H_PHASE1_END = 0.921  # 第一阶段h结束值（相对于R的比值）
H_PHASE2_END = 0.92387953251  # 第二阶段h结束值（临界值，相对于R的比值）
ANIMATION_TIME_PHASE1 = 4.0  # 第一阶段动画时间（秒）
ANIMATION_TIME_PHASE2 = 5.0  # 第二阶段动画时间（秒）

# ========== 物理参数 ==========
N_AIR = 1.0  # 空气折射率
N_GLASS = np.sqrt(3)  # 玻璃折射率

# ========== 样式参数 ==========
STROKE_WIDTH_THICK = 3  # 粗线条宽度
STROKE_WIDTH_THIN = 2  # 细线条宽度
FONT_SIZE_LARGE = 36  # 大字体
FONT_SIZE_MEDIUM = 32  # 中等字体
FONT_SIZE_FORMULA = 48  # 公式字体大小
LABEL_BUFF = 0.1  # 标签缓冲距离
H_LABEL_BUFF = 0.2  # h标注缓冲距离

# ========== 光线参数 ==========
INCIDENT_RAY_START_OFFSET = -1.0  # 入射光线起始位置偏移
ARROW_TIP_LENGTH = 0.3  # 箭头长度
RAY_EXTEND_LENGTH = 3.0  # 光线延伸长度

# ========== 标注参数 ==========
H_LINE_X_OFFSET = -0.5  # h标注线x位置偏移
H_LINE_BUFF = 0.05  # h标注线缓冲
H_LINE_TIP_LENGTH = 0.15  # h标注线箭头长度

# ========== 放大视图参数 ==========
ZOOM_FACTOR = 3.0  # 放大倍数
NORMAL_LINE_LENGTH = 0.8  # 法线长度
ARC_RADIUS = 0.3  # 角度弧半径
LABEL_POSITION_OFFSET = 0.4  # 标签位置偏移
DASH_LENGTH = 0.1  # 虚线长度

# ========== 数值阈值 ==========
EPSILON_SMALL = 1e-6  # 小阈值
EPSILON_TINY = 1e-10  # 极小阈值

# ========== 角度参数 ==========
BETA_ANGLE = np.pi / 2  # beta角固定为90度
BETA_MID_ANGLE = -np.pi / 4  # beta角标签位置（-45度）

# ========== 公式位置参数 ==========
FORMULA_RIGHT_OFFSET = 4.0  # 公式向右偏移量
