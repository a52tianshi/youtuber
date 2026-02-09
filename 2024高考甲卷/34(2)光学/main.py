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
            """创建入射光线、折射光线和h标注"""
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
            intersection_point = np.array([intersection_x, ray_y, 0])
            
            # 入射光线（从左侧到交点）
            ray_start = np.array([A[0] - 1, ray_y, 0])  # 从左侧开始
            
            # 使用Line和Arrowhead创建带箭头的线
            incident_ray_line = Line(ray_start, intersection_point, color=BLUE, stroke_width=3)
            arrow_tip = Arrow(
                intersection_point - 0.3*RIGHT, intersection_point,
                color=BLUE,
                stroke_width=3,
                buff=0,
                max_tip_length_to_length_ratio=1.0,
                max_stroke_width_to_length_ratio=10
            )
            incident_ray = VGroup(incident_ray_line, arrow_tip)
            
            # 计算折射光线
            # 折射率：n1 = 1（空气），n2 = √3（玻璃）
            n1 = 1.0
            n2 = np.sqrt(3)
            
            # 计算法线方向（从圆心B指向交点，指向玻璃内部）
            normal_vec = intersection_point - B
            normal_length = np.linalg.norm(normal_vec)
            if normal_length > 0:
                normal_vec = normal_vec / normal_length  # 归一化
            
            # 入射光线方向（水平向右）
            incident_dir = np.array([1, 0, 0])
            
            # 计算入射角（入射光线与法线的夹角）
            # 法线指向玻璃内部，入射光线从外部来
            # 入射角是入射光线与法线反方向的夹角
            cos_incident = np.dot(incident_dir, -normal_vec)  # 法线反方向（指向外部）
            sin_incident = np.sqrt(max(0, 1 - cos_incident**2))
            
            # 根据折射定律：n1*sin(θ1) = n2*sin(θ2)
            sin_refracted = (n1 / n2) * sin_incident
            
            # 检查是否发生全反射
            if sin_refracted > 1:
                # 全反射，不绘制折射光线和第三条线
                refracted_ray = VGroup()
                exit_ray = VGroup()
            else:
                # 计算折射角
                cos_refracted = np.sqrt(max(0, 1 - sin_refracted**2))
                
                # 计算折射光线方向（使用正确的向量形式Snell定律）
                # 折射光线方向 = (n1/n2) * [入射方向 - (入射方向·法线) * 法线] - cos(θ2) * 法线
                # 其中法线指向玻璃内部
                incident_normal_component = np.dot(incident_dir, -normal_vec)  # 入射方向在法线反方向的投影
                incident_tangent = incident_dir - incident_normal_component * (-normal_vec)  # 入射方向的切向分量
                
                # 折射光线的切向分量（平行于界面）
                refracted_tangent = (n1 / n2) * incident_tangent
                # 折射光线的法向分量（垂直于界面，指向玻璃内部）
                refracted_normal = -cos_refracted * normal_vec
                
                # 折射光线方向
                refracted_dir = refracted_tangent + refracted_normal
                refracted_length_dir = np.linalg.norm(refracted_dir)
                if refracted_length_dir > 0:
                    refracted_dir = refracted_dir / refracted_length_dir  # 归一化
                
                # 计算折射光线与BC边的交点
                # BC边是垂直线：x = B[0]
                # 折射光线参数方程：x = intersection_point[0] + t * refracted_dir[0]
                # 当 x = B[0] 时：t = (B[0] - intersection_point[0]) / refracted_dir[0]
                red_ray_hits_bc = False  # 标记红色光线是否到达BC边
                if abs(refracted_dir[0]) > 1e-6:  # 避免除零
                    t = (B[0] - intersection_point[0]) / refracted_dir[0]
                    if t > 0:  # 确保是向前延伸
                        refracted_end = intersection_point + refracted_dir * t
                        # 检查y坐标是否在BC边的范围内（B[1]到C[1]之间）
                        if B[1] <= refracted_end[1] <= C[1]:
                            # 交点在BC边上
                            red_ray_hits_bc = True
                        else:
                            # 如果不在BC边范围内，检查是否接近BC边端点
                            if abs(refracted_end[0] - B[0]) < 1e-6:
                                # 使用BC边的端点
                                if refracted_end[1] < B[1]:
                                    refracted_end = np.array([B[0], B[1], 0])
                                else:
                                    refracted_end = np.array([B[0], C[1], 0])
                                red_ray_hits_bc = True
                            else:
                                # 如果不在BC边上，使用足够远的点
                                refracted_end = intersection_point + refracted_dir * 3.0
                    else:
                        # 如果t <= 0，说明折射光线不指向BC边，使用足够远的点
                        refracted_end = intersection_point + refracted_dir * 3.0
                else:
                    # 如果refracted_dir[0]接近0，折射光线几乎垂直，延伸到BC边
                    refracted_end = np.array([B[0], intersection_point[1] + refracted_dir[1] * 3.0, 0])
                    # 限制在BC边范围内
                    refracted_end[1] = np.clip(refracted_end[1], B[1], C[1])
                    if B[1] <= refracted_end[1] <= C[1]:
                        red_ray_hits_bc = True
                
                refracted_ray_line = Line(intersection_point, refracted_end, color=RED, stroke_width=3)
                refracted_arrow = Arrow(
                    refracted_end - 0.3*refracted_dir, refracted_end,
                    color=RED,
                    stroke_width=3,
                    buff=0,
                    max_tip_length_to_length_ratio=1.0,
                    max_stroke_width_to_length_ratio=10
                )
                refracted_ray = VGroup(refracted_ray_line, refracted_arrow)
                
                # 计算第三条线：从BC边折射到空气（绿色）
                # 检查红色光线是否到达BC边
                if red_ray_hits_bc:
                    # BC边的法线方向（水平向右，指向空气）
                    bc_normal = np.array([1, 0, 0])  # 水平向右
                    
                    # 红色光线在BC边的入射方向（从玻璃内部来）
                    incident_dir_bc = refracted_dir
                    
                    # 计算入射角（红色光线与BC边法线的夹角）
                    # 入射角是入射光线与法线反方向的夹角（因为光线从玻璃内部来）
                    cos_incident_bc = np.dot(incident_dir_bc, -bc_normal)
                    sin_incident_bc = np.sqrt(max(0, 1 - cos_incident_bc**2))
                    
                    # 折射率：n1 = √3（玻璃），n2 = 1（空气）
                    n1_bc = np.sqrt(3)
                    n2_bc = 1.0
                    
                    # 根据折射定律：n1*sin(θ1) = n2*sin(θ2)
                    sin_refracted_bc = (n1_bc / n2_bc) * sin_incident_bc
                    
                    # 检查是否发生全反射
                    if sin_refracted_bc > 1:
                        # 全反射，不绘制第三条线
                        exit_ray = VGroup()
                    else:
                        # 计算折射角
                        cos_refracted_bc = np.sqrt(max(0, 1 - sin_refracted_bc**2))
                        
                        # 计算折射光线方向（从玻璃到空气）
                        # 入射方向的切向分量（平行于BC边，即垂直方向）
                        incident_tangent_bc = np.array([0, incident_dir_bc[1], 0])
                        incident_tangent_bc = incident_tangent_bc / (np.linalg.norm(incident_tangent_bc) + 1e-10)
                        
                        # 折射光线的切向分量
                        refracted_tangent_bc = (n1_bc / n2_bc) * incident_tangent_bc * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                        # 折射光线的法向分量（指向空气，即向右）
                        refracted_normal_bc = cos_refracted_bc * bc_normal
                        
                        # 归一化切向分量
                        if np.linalg.norm(refracted_tangent_bc) > 0:
                            refracted_tangent_bc = refracted_tangent_bc / np.linalg.norm(refracted_tangent_bc) * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                        
                        # 折射光线方向
                        exit_dir = refracted_tangent_bc + refracted_normal_bc
                        exit_length_dir = np.linalg.norm(exit_dir)
                        if exit_length_dir > 0:
                            exit_dir = exit_dir / exit_length_dir  # 归一化
                        
                        # 绘制绿色折射光线（从BC边延伸到足够远）
                        exit_length = 3.0
                        exit_end = refracted_end + exit_dir * exit_length
                        
                        exit_ray_line = Line(refracted_end, exit_end, color=GREEN, stroke_width=3)
                        exit_arrow = Arrow(
                            exit_end - 0.3*exit_dir, exit_end,
                            color=GREEN,
                            stroke_width=3,
                            buff=0,
                            max_tip_length_to_length_ratio=1.0,
                            max_stroke_width_to_length_ratio=10
                        )
                        exit_ray = VGroup(exit_ray_line, exit_arrow)
                else:
                    # 红色光线没有到达BC边，不绘制第三条线
                    exit_ray = VGroup()
            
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
            h_label = Text(f"h = {h_ratio:.3f} R", font_size=32, color=BLACK)
            h_label.next_to(h_line, LEFT, buff=0.2)
            
            return VGroup(incident_ray, refracted_ray, exit_ray, h_line, h_label)
        
        # 创建动画：h从0到0.99R
        h_tracker = ValueTracker(0)
        
        # 创建可更新的入射光线组
        incident_group = always_redraw(
            lambda: create_incident_ray(h_tracker.get_value())
        )
        
        self.add(incident_group)
        
        # 第一部分：h从0增加到0.919R，正常速度（4秒）
        self.play(
            h_tracker.animate.set_value(0.919 * R),
            run_time=4,
            rate_func=linear
        )
        
        # 第二部分：h从0.919R增加到0.925R，速度放慢10倍（40秒）
        self.play(
            h_tracker.animate.set_value(0.925 * R),
            run_time=10,  # 10秒
            rate_func=linear
        )
        
        # 第三部分：h慢慢减小，直到绿色出射光线刚好出现
        # 从0.925R减小到0.923R（临界值），让绿色光线出现
        self.play(
            h_tracker.animate.set_value(0.923 * R),
            run_time=5,  # 20秒，慢慢减小
            rate_func=linear
        )
        
        self.wait(1)
