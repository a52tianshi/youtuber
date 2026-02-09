from manim import *
import numpy as np

class OpticalAnimation(Scene):
    def construct(self):
        # 设置背景为白色
        self.camera.background_color = WHITE
        
        # 设置参数
        R = 3.0  # 半径
        B = np.array([2, -1, 0])  # B点坐标（圆心，右下角）
        A = B + np.array([-R, 0, 0])  # A点坐标（左下角）
        C = B + np.array([0, R, 0])  # C点坐标（右上角）
        
        # 绘制四分之一圆（圆心B，从A到C，顺时针）
        # 从A点（左侧，角度PI）到C点（上方，角度PI/2），顺时针90度
        arc = Arc(
            radius=R,
            start_angle=PI,  # 从A点（左侧）开始
            angle=-PI/2,  # 顺时针90度到C点
            arc_center=B,
            color=BLACK,
            stroke_width=3
        )
        
        # 绘制AB边（水平底边）
        AB = Line(A, B, color=BLACK, stroke_width=3)
        
        # 绘制BC边（垂直右边）
        BC = Line(B, C, color=BLACK, stroke_width=3)
        
        # 标注点A、B、C
        label_A = Text("A", font_size=36, color=BLACK).next_to(A, DOWN+LEFT, buff=0.1)
        label_B = Text("B", font_size=36, color=BLACK).next_to(B, DOWN+RIGHT, buff=0.1)
        label_C = Text("C", font_size=36, color=BLACK).next_to(C, UP+RIGHT, buff=0.1)
        
        # 添加所有静态元素
        self.add(arc, AB, BC, label_A, label_B, label_C)
        
        # 创建入射光线和标注h的组
        def create_incident_ray(h_value):
            """创建入射光线和h标注"""
            # 入射光线位置：平行于AB，距离AB为h
            # AB在y=B[1]，光线在y=B[1]+h
            ray_y = B[1] + h_value
            
            # 计算光线与圆弧的交点
            # 圆弧方程：(x-Bx)² + (y-By)² = R²
            # y = ray_y, 求x
            dy = ray_y - B[1]
            dx_squared = R**2 - dy**2
            
            if dx_squared < 0:
                # 如果h太大，光线不与圆弧相交
                return VGroup()
            
            dx = np.sqrt(dx_squared)
            intersection_x = B[0] - dx  # 左侧交点（因为圆弧在左侧）
            
            # 入射光线（从左侧到交点）
            ray_start = np.array([A[0] - 1, ray_y, 0])  # 从左侧开始
            ray_end = np.array([intersection_x, ray_y, 0])
            
            # 使用Line和Arrowhead创建带箭头的线
            incident_ray_line = Line(ray_start, ray_end, color=BLUE, stroke_width=3)
            arrow_tip = Arrow(
                ray_end - 0.3*RIGHT, ray_end,
                color=BLUE,
                stroke_width=3,
                buff=0,
                max_tip_length_to_length_ratio=1.0,
                max_stroke_width_to_length_ratio=10
            )
            incident_ray = VGroup(incident_ray_line, arrow_tip)
            
            # 标注h的垂直线段（从AB到光线）
            h_line_x = A[0] - 0.5  # 标注线的x位置
            h_line_start = np.array([h_line_x, B[1], 0])  # AB边上的点
            h_line_end = np.array([h_line_x, ray_y, 0])  # 光线上的点
            
            # 使用DoubleArrow创建双向箭头
            h_line = DoubleArrow(
                h_line_start, h_line_end,
                color=BLACK,
                stroke_width=2,
                buff=0.05,
                tip_length=0.15
            )
            
            # h标注文字：显示 h = (h/R) R
            h_ratio = h_value / R
            h_label = Text(f"h = {h_ratio:.2f} R", font_size=32, color=BLACK)
            h_label.next_to(h_line, LEFT, buff=0.2)
            
            return VGroup(incident_ray, h_line, h_label)
        
        # 创建动画：h从0到R
        h_tracker = ValueTracker(0)
        
        # 创建可更新的入射光线组
        incident_group = always_redraw(
            lambda: create_incident_ray(h_tracker.get_value())
        )
        
        self.add(incident_group)
        
        # 动画：h从0增加到R，用时5秒
        self.play(
            h_tracker.animate.set_value(R),
            run_time=5,
            rate_func=linear
        )
        
        self.wait(1)
