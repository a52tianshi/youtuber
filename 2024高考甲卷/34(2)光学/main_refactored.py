"""
主场景文件 - 重构版本
使用模块化设计，代码更清晰易维护
"""
from manim import *
import numpy as np

# 导入配置和工具模块
from config import *
from scene_builder import create_static_elements
from formula_renderer import create_formula_group

# 配置画布大小
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT


class OpticalAnimation(Scene):
    """光学动画场景类"""
    
    def construct(self):
        """主构造方法"""
        # 设置背景为白色
        self.camera.background_color = WHITE
        
        # 创建静态元素
        arc, AB, BC, label_A, label_B, label_C, A, B, C = create_static_elements()
        self.add(arc, AB, BC, label_A, label_B, label_C)
        
        # 创建入射光线函数（使用配置常量）
        def create_incident_ray(h_value):
            """创建入射光线、折射光线和h标注"""
            return self._create_incident_ray_group(h_value, A, B, C, RADIUS)
        
        # 创建动画
        self._create_animation(create_incident_ray, A, B, C, arc, AB, BC, label_A, label_B, label_C)
    
    def _create_incident_ray_group(self, h_value, A, B, C, R):
        """
        创建入射光线组（内部方法）
        注意：这个函数很复杂，包含大量物理计算，暂时保留原逻辑
        """
        # TODO: 未来可以进一步重构，将光线计算提取到 ray_calculator 模块
        # 这里暂时保留原实现，但使用 config 中的常量
        
        # 入射光线位置：平行于AB，距离AB为h
        ray_y = B[1] + h_value
        
        # 计算光线与圆弧的交点
        dy = ray_y - B[1]
        dx_squared = R**2 - dy**2
        
        if dx_squared < 0:
            return VGroup()
        
        dx = np.sqrt(dx_squared)
        intersection_x = B[0] - dx
        intersection_point = np.array([intersection_x, ray_y, 0])
        
        # 入射光线
        ray_start = np.array([A[0] + INCIDENT_RAY_START_OFFSET, ray_y, 0])
        incident_ray_line = Line(ray_start, intersection_point, color=BLUE, stroke_width=STROKE_WIDTH_THICK)
        arrow_tip = Arrow(
            intersection_point - ARROW_TIP_LENGTH*RIGHT, intersection_point,
            color=BLUE,
            stroke_width=STROKE_WIDTH_THICK,
            buff=0,
            max_tip_length_to_length_ratio=1.0,
            max_stroke_width_to_length_ratio=10
        )
        incident_ray = VGroup(incident_ray_line, arrow_tip)
        
        # 计算折射光线（使用 Snell 定律）
        n1 = N_AIR
        n2 = N_GLASS
        
        normal_vec = intersection_point - B
        normal_length = np.linalg.norm(normal_vec)
        if normal_length > 0:
            normal_vec = normal_vec / normal_length
        
        incident_dir = np.array([1, 0, 0])
        cos_incident = np.dot(incident_dir, -normal_vec)
        sin_incident = np.sqrt(max(0, 1 - cos_incident**2))
        sin_refracted = (n1 / n2) * sin_incident
        
        if sin_refracted > 1:
            refracted_ray = VGroup()
            exit_ray = VGroup()
        else:
            # 计算折射光线方向
            cos_refracted = np.sqrt(max(0, 1 - sin_refracted**2))
            incident_normal_component = np.dot(incident_dir, -normal_vec)
            incident_tangent = incident_dir - incident_normal_component * (-normal_vec)
            refracted_tangent = (n1 / n2) * incident_tangent
            refracted_normal = -cos_refracted * normal_vec
            refracted_dir = refracted_tangent + refracted_normal
            refracted_length_dir = np.linalg.norm(refracted_dir)
            if refracted_length_dir > 0:
                refracted_dir = refracted_dir / refracted_length_dir
            
            # 计算折射光线与BC边的交点
            red_ray_hits_bc = False
            if abs(refracted_dir[0]) > EPSILON_SMALL:
                t = (B[0] - intersection_point[0]) / refracted_dir[0]
                if t > 0:
                    refracted_end = intersection_point + refracted_dir * t
                    if B[1] <= refracted_end[1] <= C[1]:
                        red_ray_hits_bc = True
                    else:
                        if abs(refracted_end[0] - B[0]) < EPSILON_SMALL:
                            if refracted_end[1] < B[1]:
                                refracted_end = np.array([B[0], B[1], 0])
                            else:
                                refracted_end = np.array([B[0], C[1], 0])
                            red_ray_hits_bc = True
                        else:
                            refracted_end = intersection_point + refracted_dir * RAY_EXTEND_LENGTH
                else:
                    refracted_end = intersection_point + refracted_dir * RAY_EXTEND_LENGTH
            else:
                refracted_end = np.array([B[0], intersection_point[1] + refracted_dir[1] * RAY_EXTEND_LENGTH, 0])
                refracted_end[1] = np.clip(refracted_end[1], B[1], C[1])
                if B[1] <= refracted_end[1] <= C[1]:
                    red_ray_hits_bc = True
            
            refracted_ray_line = Line(intersection_point, refracted_end, color=RED, stroke_width=STROKE_WIDTH_THICK)
            refracted_arrow = Arrow(
                refracted_end - ARROW_TIP_LENGTH*refracted_dir, refracted_end,
                color=RED,
                stroke_width=STROKE_WIDTH_THICK,
                buff=0,
                max_tip_length_to_length_ratio=1.0,
                max_stroke_width_to_length_ratio=10
            )
            refracted_ray = VGroup(refracted_ray_line, refracted_arrow)
            
            # 计算第三条线：从BC边折射到空气（绿色）
            if red_ray_hits_bc:
                bc_normal = np.array([1, 0, 0])
                incident_dir_bc = refracted_dir
                cos_incident_bc = np.dot(incident_dir_bc, -bc_normal)
                sin_incident_bc = np.sqrt(max(0, 1 - cos_incident_bc**2))
                n1_bc = N_GLASS
                n2_bc = N_AIR
                sin_refracted_bc = (n1_bc / n2_bc) * sin_incident_bc
                
                if sin_refracted_bc > 1:
                    exit_ray = VGroup()
                else:
                    cos_refracted_bc = np.sqrt(max(0, 1 - sin_refracted_bc**2))
                    incident_tangent_bc = np.array([0, incident_dir_bc[1], 0])
                    incident_tangent_bc = incident_tangent_bc / (np.linalg.norm(incident_tangent_bc) + EPSILON_TINY)
                    refracted_tangent_bc = (n1_bc / n2_bc) * incident_tangent_bc * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                    if np.linalg.norm(refracted_tangent_bc) > 0:
                        refracted_tangent_bc = refracted_tangent_bc / np.linalg.norm(refracted_tangent_bc) * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                    refracted_normal_bc = cos_refracted_bc * bc_normal
                    exit_dir = refracted_tangent_bc + refracted_normal_bc
                    exit_length_dir = np.linalg.norm(exit_dir)
                    if exit_length_dir > 0:
                        exit_dir = exit_dir / exit_length_dir
                    
                    exit_length = RAY_EXTEND_LENGTH
                    exit_end = refracted_end + exit_dir * exit_length
                    exit_ray_line = Line(refracted_end, exit_end, color=GREEN, stroke_width=STROKE_WIDTH_THICK)
                    exit_arrow = Arrow(
                        exit_end - ARROW_TIP_LENGTH*exit_dir, exit_end,
                        color=GREEN,
                        stroke_width=STROKE_WIDTH_THICK,
                        buff=0,
                        max_tip_length_to_length_ratio=1.0,
                        max_stroke_width_to_length_ratio=10
                    )
                    exit_ray = VGroup(exit_ray_line, exit_arrow)
            else:
                exit_ray = VGroup()
        
        # 标注h的垂直线段
        h_line_x = A[0] + H_LINE_X_OFFSET
        h_line_start = np.array([h_line_x, B[1], 0])
        h_line_end = np.array([h_line_x, ray_y, 0])
        h_line = DoubleArrow(
            h_line_start, h_line_end,
            color=BLACK,
            stroke_width=STROKE_WIDTH_THIN,
            buff=H_LINE_BUFF,
            tip_length=H_LINE_TIP_LENGTH
        )
        h_ratio = h_value / R
        h_label = Text(f"h = {h_ratio:.3f} R", font_size=FONT_SIZE_MEDIUM, color=BLACK)
        h_label.next_to(h_line, LEFT, buff=H_LABEL_BUFF)
        
        return VGroup(incident_ray, refracted_ray, exit_ray, h_line, h_label)
    
    def _create_animation(self, create_incident_ray, A, B, C, arc, AB, BC, label_A, label_B, label_C):
        """创建动画序列（内部方法）"""
        # 创建动画：h从0到临界值
        h_tracker = ValueTracker(H_START)
        
        incident_group = always_redraw(
            lambda: create_incident_ray(h_tracker.get_value())
        )
        self.add(incident_group)
        
        # 第一部分：h从0增加到H_PHASE1_END*R
        self.play(
            h_tracker.animate.set_value(H_PHASE1_END * RADIUS),
            run_time=ANIMATION_TIME_PHASE1,
            rate_func=linear
        )
        
        # 第二部分：h从H_PHASE1_END*R增加到临界值H_PHASE2_END*R
        self.play(
            h_tracker.animate.set_value(H_PHASE2_END * RADIUS),
            run_time=ANIMATION_TIME_PHASE2,
            rate_func=linear
        )
        
        # 第三部分：放大视图和显示公式
        current_h = h_tracker.get_value()
        self._create_zoom_view(current_h, create_incident_ray, A, B, C, 
                              arc, AB, BC, label_A, label_B, label_C)
    
    def _create_zoom_view(self, current_h, create_incident_ray, A, B, C,
                         arc, AB, BC, label_A, label_B, label_C):
        """创建放大视图（内部方法）"""
        # TODO: 这部分逻辑也可以进一步提取到单独的模块
        # 这里暂时保留原实现，但使用 config 中的常量
        
        R = RADIUS
        ray_y = B[1] + current_h
        dy = ray_y - B[1]
        dx_squared = R**2 - dy**2
        
        if dx_squared >= 0:
            dx = np.sqrt(dx_squared)
            intersection_x = B[0] - dx
            intersection_point = np.array([intersection_x, ray_y, 0])
            
            # 计算红色光线与BC边的交点（简化版本，实际需要完整计算）
            # 这里需要完整的折射计算逻辑...
            # 为了简化，我们直接使用 create_incident_ray 的结果
            
            # 创建固定版本的入射光线组
            fixed_incident_group = create_incident_ray(current_h)
            self.remove(*self.mobjects)  # 移除所有动态元素
            self.add(arc, AB, BC, label_A, label_B, label_C, fixed_incident_group)
            
            # 创建公式组
            formula_group = create_formula_group()
            if formula_group:
                self.add(formula_group)
                self.play(FadeIn(formula_group), run_time=1)
            
            self.wait(3)
