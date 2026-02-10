"""
场景构建模块
处理静态图形元素的创建（圆弧、线段、标签等）
"""
from manim import *
import numpy as np
from config import (
    RADIUS, B_POINT_X, B_POINT_Y,
    STROKE_WIDTH_THICK, FONT_SIZE_LARGE, LABEL_BUFF
)


def create_static_elements():
    """
    创建静态图形元素（圆弧、线段、标签）
    
    Returns:
        tuple: (arc, AB, BC, label_A, label_B, label_C, A, B, C)
            所有静态元素的元组
    """
    R = RADIUS
    B = np.array([B_POINT_X, B_POINT_Y, 0])  # B点坐标（圆心，右下角）
    A = B + np.array([-R, 0, 0])  # A点坐标（左下角）
    C = B + np.array([0, R, 0])  # C点坐标（右上角）
    
    # 绘制四分之一圆（圆心B，从A到C，顺时针）
    arc = Arc(
        radius=R,
        start_angle=PI,  # 从A点（左侧）开始
        angle=-PI/2,  # 顺时针90度到C点
        arc_center=B,
        color=BLACK,
        stroke_width=STROKE_WIDTH_THICK
    )
    
    # 绘制AB边（水平底边）
    AB = Line(A, B, color=BLACK, stroke_width=STROKE_WIDTH_THICK)
    
    # 绘制BC边（垂直右边）
    BC = Line(B, C, color=BLACK, stroke_width=STROKE_WIDTH_THICK)
    
    # 标注点A、B、C
    label_A = Text("A", font_size=FONT_SIZE_LARGE, color=BLACK).next_to(A, DOWN+LEFT, buff=LABEL_BUFF)
    label_B = Text("B", font_size=FONT_SIZE_LARGE, color=BLACK).next_to(B, DOWN+RIGHT, buff=LABEL_BUFF)
    label_C = Text("C", font_size=FONT_SIZE_LARGE, color=BLACK).next_to(C, UP+RIGHT, buff=LABEL_BUFF)
    
    return arc, AB, BC, label_A, label_B, label_C, A, B, C
