"""
主场景文件
使用模块化设计，代码更清晰易维护
"""
from manim import *
import numpy as np

# 导入配置和工具模块
from config import *
from scene_builder import create_static_elements
from formula_renderer import create_formula_group, create_arc_formula_group
from latex_utils import check_latex_available, create_tex_template

# 配置画布大小
config.frame_width = FRAME_WIDTH
config.frame_height = FRAME_HEIGHT

class OpticalAnimation(Scene):
    """光学动画场景类"""
    
    def construct(self):
        # 设置背景为白色
        self.camera.background_color = WHITE
        
        # 创建静态元素（使用模块化函数）
        arc, AB, BC, label_A, label_B, label_C, A, B, C = create_static_elements()
        self.add(arc, AB, BC, label_A, label_B, label_C)
        
        # 设置参数（从配置导入）
        R = RADIUS
        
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
            ray_start = np.array([A[0] + INCIDENT_RAY_START_OFFSET, ray_y, 0])  # 从左侧开始
            
            # 使用Line和Arrowhead创建带箭头的线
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
            
            # 计算折射光线
            # 折射率：n1 = 1（空气），n2 = √3（玻璃）
            n1 = N_AIR
            n2 = N_GLASS
            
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
                if abs(refracted_dir[0]) > EPSILON_SMALL:  # 避免除零
                    t = (B[0] - intersection_point[0]) / refracted_dir[0]
                    if t > 0:  # 确保是向前延伸
                        refracted_end = intersection_point + refracted_dir * t
                        # 检查y坐标是否在BC边的范围内（B[1]到C[1]之间）
                        if B[1] <= refracted_end[1] <= C[1]:
                            # 交点在BC边上
                            red_ray_hits_bc = True
                        else:
                            # 如果不在BC边范围内，检查是否接近BC边端点
                            if abs(refracted_end[0] - B[0]) < EPSILON_SMALL:
                                # 使用BC边的端点
                                if refracted_end[1] < B[1]:
                                    refracted_end = np.array([B[0], B[1], 0])
                                else:
                                    refracted_end = np.array([B[0], C[1], 0])
                                red_ray_hits_bc = True
                            else:
                                # 如果不在BC边上，使用足够远的点
                                refracted_end = intersection_point + refracted_dir * RAY_EXTEND_LENGTH
                    else:
                        # 如果t <= 0，说明折射光线不指向BC边，使用足够远的点
                        refracted_end = intersection_point + refracted_dir * self.RAY_EXTEND_LENGTH
                else:
                    # 如果refracted_dir[0]接近0，折射光线几乎垂直，延伸到BC边
                    refracted_end = np.array([B[0], intersection_point[1] + refracted_dir[1] * RAY_EXTEND_LENGTH, 0])
                    # 限制在BC边范围内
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
                    n1_bc = N_GLASS
                    n2_bc = N_AIR
                    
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
                        incident_tangent_bc = incident_tangent_bc / (np.linalg.norm(incident_tangent_bc) + EPSILON_TINY)
                        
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
                    # 红色光线没有到达BC边，不绘制第三条线
                    exit_ray = VGroup()
            
            # 标注h的垂直线段（从AB到光线）
            h_line_x = A[0] + H_LINE_X_OFFSET  # 标注线的x位置
            h_line_start = np.array([h_line_x, B[1], 0])  # AB边上的点
            h_line_end = np.array([h_line_x, ray_y, 0])  # 光线上的点
            
            # 使用DoubleArrow创建双向箭头
            h_line = DoubleArrow(
                h_line_start, h_line_end,
                color=BLACK,
                stroke_width=STROKE_WIDTH_THIN,
                buff=H_LINE_BUFF,
                tip_length=H_LINE_TIP_LENGTH
            )
            
            # h标注文字：显示 h = (h/R) R
            h_ratio = h_value / R
            h_label = Text(f"h = {h_ratio:.3f} R", font_size=FONT_SIZE_MEDIUM, color=BLACK)
            h_label.next_to(h_line, LEFT, buff=H_LABEL_BUFF)
            
            return VGroup(incident_ray, refracted_ray, exit_ray, h_line, h_label)
        
        # 创建动画：h从H_START到H_PHASE2_END*R
        h_tracker = ValueTracker(H_START)
        
        # 创建可更新的入射光线组
        incident_group = always_redraw(
            lambda: create_incident_ray(h_tracker.get_value())
        )
        
        self.add(incident_group)
        
        # 第一部分：h从0增加到H_PHASE1_END*R，正常速度
        self.play(
            h_tracker.animate.set_value(H_PHASE1_END * R),
            run_time=ANIMATION_TIME_PHASE1,
            rate_func=linear
        )
        
        # 第二部分：h从H_PHASE1_END*R增加到临界值H_PHASE2_END*R
        self.play(
            h_tracker.animate.set_value(H_PHASE2_END * R),
            run_time=ANIMATION_TIME_PHASE2,
            rate_func=linear
        )
        
        # 第三部分：放大红色和绿色光线与BC边的交点区域
        # 获取当前h值对应的交点位置（使用动画结束时的h值）
        current_h = h_tracker.get_value()
        
        # 直接使用create_incident_ray函数中已有的逻辑来计算交点
        # 但为了简化，我们重新计算一次
        ray_y = B[1] + current_h
        dy = ray_y - B[1]
        dx_squared = R**2 - dy**2
        
        # 确保能计算交点
        if dx_squared >= 0:
            dx = np.sqrt(dx_squared)
            intersection_x = B[0] - dx
            intersection_point = np.array([intersection_x, ray_y, 0])
            
            # 计算红色光线与BC边的交点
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
            
            if sin_refracted <= 1:
                cos_refracted = np.sqrt(max(0, 1 - sin_refracted**2))
                incident_normal_component = np.dot(incident_dir, -normal_vec)
                incident_tangent = incident_dir - incident_normal_component * (-normal_vec)
                refracted_tangent = (n1 / n2) * incident_tangent
                refracted_normal = -cos_refracted * normal_vec
                refracted_dir = refracted_tangent + refracted_normal
                refracted_length_dir = np.linalg.norm(refracted_dir)
                if refracted_length_dir > 0:
                    refracted_dir = refracted_dir / refracted_length_dir
                
                # 计算红色光线与BC边的交点
                if abs(refracted_dir[0]) > EPSILON_SMALL:
                    t = (B[0] - intersection_point[0]) / refracted_dir[0]
                    if t > 0:
                        bc_intersection = intersection_point + refracted_dir * t
                        bc_intersection[1] = np.clip(bc_intersection[1], B[1], C[1])
                        bc_intersection[0] = B[0]  # 确保在BC边上
                        
                        # 创建放大区域
                        zoom_factor = ZOOM_FACTOR
                        # 法线与BC的交点就是bc_intersection
                        intersection_point_bc = bc_intersection.copy()
                        
                        # 计算绿色光线方向（如果存在）
                        bc_normal = np.array([1, 0, 0])
                        incident_dir_bc = refracted_dir
                        cos_incident_bc = np.dot(incident_dir_bc, -bc_normal)
                        sin_incident_bc = np.sqrt(max(0, 1 - cos_incident_bc**2))
                        n1_bc = N_GLASS
                        n2_bc = N_AIR
                        sin_refracted_bc = (n1_bc / n2_bc) * sin_incident_bc
                        
                        if sin_refracted_bc <= 1:
                            cos_refracted_bc = np.sqrt(max(0, 1 - sin_refracted_bc**2))
                            incident_tangent_bc = np.array([0, incident_dir_bc[1], 0])
                            if np.linalg.norm(incident_tangent_bc) > EPSILON_TINY:
                                incident_tangent_bc = incident_tangent_bc / np.linalg.norm(incident_tangent_bc) * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                            refracted_tangent_bc = (n1_bc / n2_bc) * incident_tangent_bc * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                            refracted_normal_bc = cos_refracted_bc * bc_normal
                            exit_dir = refracted_tangent_bc + refracted_normal_bc
                            exit_length_dir = np.linalg.norm(exit_dir)
                            if exit_length_dir > 0:
                                exit_dir = exit_dir / exit_length_dir
                            
                            # 第一步：在原位置添加法线和角度标记
                            # 绘制法线（虚线，过交点intersection_point_bc，垂直于BC边）
                            normal_length_line = NORMAL_LINE_LENGTH
                            normal_start = intersection_point_bc - bc_normal * normal_length_line
                            normal_end = intersection_point_bc + bc_normal * normal_length_line
                            normal_line = DashedLine(normal_start, normal_end, color=BLACK, stroke_width=STROKE_WIDTH_THICK, dash_length=DASH_LENGTH)
                            
                            # 计算角度
                            # 红色光线方向需要取反（因为refracted_dir是从玻璃内部指向BC边，我们需要从BC边指向玻璃内部的方向）
                            red_ray_dir = -refracted_dir  # 取反，得到从BC边指向玻璃内部的方向
                            
                            # alpha角：红色光线与法线反方向的夹角（入射角）
                            # 法线反方向是向左（-bc_normal = [-1, 0, 0]）
                            alpha_angle = np.arccos(np.clip(np.dot(red_ray_dir, -bc_normal), -1, 1))
                            
                            # 绿色光线方向需要取反（因为exit_dir是从BC边指向空气，我们需要从空气指向BC边的方向来计算折射角）
                            green_ray_dir = -exit_dir  # 取反，得到从空气指向BC边的方向
                            
                            # beta角：绿色光线与法线的夹角（折射角）
                            # 法线方向是向右（bc_normal = [1, 0, 0]）
                            beta_angle = np.arccos(np.clip(np.dot(green_ray_dir, bc_normal), -1, 1))
                            
                            # 计算红色光线和绿色光线的角度（相对于x轴）
                            red_angle_from_x = np.arctan2(red_ray_dir[1], red_ray_dir[0])
                            green_angle_from_x = np.arctan2(green_ray_dir[1], green_ray_dir[0])
                            
                            # 绘制角度弧线（以intersection_point_bc为中心）
                            arc_radius = ARC_RADIUS
                            # alpha角弧：从法线反方向（向左，角度PI）到红色光线
                            # 红色光线应该在左上方，从PI顺时针到红色光线
                            # 使用alpha_angle，但方向需要根据红色光线的位置确定
                            if red_ray_dir[1] > 0:
                                # 红色光线向上，从PI顺时针旋转alpha_angle
                                alpha_arc_angle = -alpha_angle
                            else:
                                # 红色光线向下，从PI逆时针旋转alpha_angle
                                alpha_arc_angle = alpha_angle
                            
                            red_arc = Arc(
                                radius=arc_radius,
                                start_angle=PI,  # 法线反方向（向左）
                                angle=alpha_arc_angle,  # alpha角（小于45度）
                                arc_center=intersection_point_bc,
                                color=BLACK,
                                stroke_width=STROKE_WIDTH_THICK
                            )
                            # beta角弧：从法线方向（向右，角度0）到90度（垂直向下）
                            # beta角固定为90度
                            green_arc = Arc(
                                radius=arc_radius,
                                start_angle=0,  # 法线方向（向右）
                                angle=-BETA_ANGLE,  # 90度（垂直向下）
                                arc_center=intersection_point_bc,
                                color=BLACK,
                                stroke_width=STROKE_WIDTH_THICK
                            )
                            
                            # 标注角度（以intersection_point_bc为中心）
                            alpha_label = Text("α", font_size=FONT_SIZE_MEDIUM, color=BLACK)
                            # alpha角弧从PI开始，如果顺时针旋转-alpha_angle，中点角度是PI - alpha_angle/2
                            # 如果逆时针旋转alpha_angle，中点角度是PI + alpha_angle/2
                            if red_ray_dir[1] > 0:
                                alpha_mid_angle = PI - alpha_angle / 2  # 顺时针，中点在上方
                            else:
                                alpha_mid_angle = PI + alpha_angle / 2  # 逆时针，中点在下方
                            alpha_pos = intersection_point_bc + LABEL_POSITION_OFFSET * np.array([np.cos(alpha_mid_angle), np.sin(alpha_mid_angle), 0])
                            alpha_label.move_to(alpha_pos)
                            
                            beta_label = Text("β", font_size=FONT_SIZE_MEDIUM, color=BLACK)
                            # beta角固定为90度，标签放在-45度位置（90度角弧的中点，右下方向）
                            beta_mid_angle = BETA_MID_ANGLE  # -45度（右下方向）
                            beta_pos = intersection_point_bc + LABEL_POSITION_OFFSET * np.array([np.cos(beta_mid_angle), np.sin(beta_mid_angle), 0])
                            beta_label.move_to(beta_pos)
                            
                            # 添加法线和角度标记到场景（在原位置）
                            annotation_group = VGroup(normal_line, red_arc, green_arc, alpha_label, beta_label)
                            self.add(annotation_group)
                            self.wait(1)
                            
                            # 第二步：将整个场景移动到交点区域并放大（摄像机移动效果）
                            # 先创建固定版本的入射光线组（替换动态的）
                            fixed_incident_group = create_incident_ray(current_h)
                            self.remove(incident_group)
                            self.add(fixed_incident_group)
                            
                            # 将所有场景元素组成一个组，作为整体移动和缩放
                            all_scene_elements = VGroup(
                                arc, AB, BC, 
                                label_A, label_B, label_C,
                                fixed_incident_group,
                                annotation_group
                            )
                            
                            # 计算需要移动的偏移量（将法线与BC的交点intersection_point_bc移动到画面中心ORIGIN）
                            offset = ORIGIN - intersection_point_bc
                            
                            # 将整个场景作为一个整体移动和放大（就像摄像机移动）
                            # 先移动到中心，然后以中心为基准放大
                            self.play(
                                all_scene_elements.animate.shift(offset),
                                run_time=1
                            )
                            # 然后以ORIGIN为中心放大
                            self.play(
                                all_scene_elements.animate.scale(zoom_factor, about_point=ORIGIN),
                                run_time=1
                            )
                            
                            # 在右侧添加公式（使用模块化函数）
                            formula_group = create_formula_group()
                            if formula_group:
                                # 显示公式
                                self.play(FadeIn(formula_group), run_time=1)
                            self.wait(3)
        
        # 第四部分：新场景 - 移动到蓝红光线交点（入射光线与圆弧的交点），绘制法线和角度标注
        current_h = h_tracker.get_value()
        self._create_arc_intersection_view(current_h, create_incident_ray, A, B, C, R,
                                          arc, AB, BC, label_A, label_B, label_C)
        
        self.wait(1)
    
    def _create_arc_intersection_view(self, current_h, create_incident_ray, A, B, C, R,
                                     arc, AB, BC, label_A, label_B, label_C):
        """
        创建圆弧交点视图：移动到蓝红光线交点，绘制法线和角度标注
        
        Args:
            current_h: 当前h值
            create_incident_ray: 创建入射光线的函数
            A, B, C: 三个顶点坐标
            R: 半径
            arc, AB, BC, label_A, label_B, label_C: 静态元素
        """
        # 先清除所有场景元素，重新开始
        self.clear()
        
        # 重新创建静态元素（确保在原始位置）
        arc, AB, BC, label_A, label_B, label_C, A_new, B_new, C_new = create_static_elements()
        self.add(arc, AB, BC, label_A, label_B, label_C)
        
        # 计算入射光线与圆弧的交点
        ray_y = B_new[1] + current_h
        dy = ray_y - B_new[1]
        dx_squared = R**2 - dy**2
        
        if dx_squared < 0:
            return
        
        dx = np.sqrt(dx_squared)
        intersection_x = B_new[0] - dx
        intersection_point = np.array([intersection_x, ray_y, 0])
        
        # 计算法线方向（从圆心B指向交点，指向玻璃内部）
        normal_vec = intersection_point - B_new
        normal_length = np.linalg.norm(normal_vec)
        if normal_length > 0:
            normal_vec = normal_vec / normal_length
        
        # 第一步：创建固定版本的入射光线组
        fixed_incident_group = create_incident_ray(current_h)
        self.add(fixed_incident_group)
        
        # 计算蓝色光线（入射光线）方向
        blue_ray_dir = np.array([1, 0, 0])  # 水平向右
        
        # 计算红色光线（折射光线）方向
        n1 = N_AIR
        n2 = N_GLASS
        incident_dir = np.array([1, 0, 0])
        cos_incident = np.dot(incident_dir, -normal_vec)
        sin_incident = np.sqrt(max(0, 1 - cos_incident**2))
        sin_refracted = (n1 / n2) * sin_incident
        
        if sin_refracted <= 1:
            cos_refracted = np.sqrt(max(0, 1 - sin_refracted**2))
            incident_normal_component = np.dot(incident_dir, -normal_vec)
            incident_tangent = incident_dir - incident_normal_component * (-normal_vec)
            refracted_tangent = (n1 / n2) * incident_tangent
            refracted_normal = -cos_refracted * normal_vec
            red_ray_dir = refracted_tangent + refracted_normal
            red_ray_length = np.linalg.norm(red_ray_dir)
            if red_ray_length > 0:
                red_ray_dir = red_ray_dir / red_ray_length
        else:
            red_ray_dir = None
        
        # 绘制法线（虚线）
        normal_start = intersection_point - normal_vec * NORMAL_LINE_LENGTH
        normal_end = intersection_point + normal_vec * NORMAL_LINE_LENGTH
        normal_line = DashedLine(normal_start, normal_end, color=BLACK, 
                                stroke_width=STROKE_WIDTH_THICK, dash_length=DASH_LENGTH)
        
        # 计算角度 theta（蓝色光线反向与法线的夹角）
        # 蓝色光线反向（向左）
        blue_ray_dir_reverse = -blue_ray_dir  # [-1, 0, 0]（水平向左）
        # 法线反方向（指向外部，即从交点指向圆心方向）
        normal_reverse = -normal_vec
        # 计算蓝色光线反向与法线反方向的夹角
        cos_theta = np.clip(np.dot(blue_ray_dir_reverse, normal_reverse), -1, 1)
        theta_angle = np.arccos(cos_theta)
        
        # 确保 theta 小于 90 度
        if theta_angle > PI / 2:
            theta_angle = PI - theta_angle
        
        # 计算角度 phi（红线与法线的夹角）
        if red_ray_dir is not None:
            # phi 是折射光线与法线反方向的夹角（从玻璃内部看）
            phi_angle = np.arccos(np.clip(np.dot(red_ray_dir, normal_reverse), -1, 1))
        else:
            phi_angle = None
        
        # 绘制角度弧和标签
        arc_radius = ARC_RADIUS
        
        # theta 角弧：从蓝色光线反向到法线正方向（左上方向）
        normal_reverse_angle = np.arctan2(normal_reverse[1], normal_reverse[0])
        normal_angle = normal_reverse_angle + PI
        blue_reverse_angle = np.arctan2(blue_ray_dir_reverse[1], blue_ray_dir_reverse[0])  # PI（水平向左）
        
        # 绘制 theta 角弧（在对顶角位置，对面）
        # theta_angle 已经是小于90度的角度
        # 从蓝色光线开始，向上（逆时针）旋转，使用补角使其在对顶角位置
        blue_angle = np.arctan2(blue_ray_dir[1], blue_ray_dir[0])  # 0（水平向右）
        # 蓝色反向
        blue_reverse_angle = np.arctan2(blue_ray_dir_reverse[1], blue_ray_dir_reverse[0])  # PI（水平向左）
        # 计算从蓝色光线到法线正方向的角度差
        angle_to_normal = normal_angle - blue_reverse_angle
        # 归一化到 [-PI, PI]
        if angle_to_normal > PI:
            angle_to_normal -= 2 * PI
        elif angle_to_normal < -PI:
            angle_to_normal += 2 * PI
        
        theta_arc = Arc(
            radius=arc_radius,
            start_angle=blue_reverse_angle,  # 从蓝色光线反向（水平向左，角度PI）开始
            angle=angle_to_normal,  # 旋转到法线反方向，在对顶角位置
            arc_center=intersection_point,
            color=BLACK,
            stroke_width=STROKE_WIDTH_THICK
        )
        
        # theta 标签：左上方向
        theta_mid_angle = normal_reverse_angle - theta_angle / 2
        # 调整位置：向左上移动（约 135 度，即 3*PI/4）
        theta_offset_angle = 3 * PI / 4  # 左上方向（135度）
        theta_pos = intersection_point + LABEL_POSITION_OFFSET * 1.2 * np.array([np.cos(theta_offset_angle), np.sin(theta_offset_angle), 0])
        theta_label = Text("θ", font_size=FONT_SIZE_MEDIUM, color=BLACK)
        theta_label.move_to(theta_pos)
        
        # phi 角弧和标签（如果红色光线存在）
        phi_arc = None
        phi_label = None
        if red_ray_dir is not None and phi_angle is not None:
            phi_arc = Arc(
                radius=arc_radius * 0.7,  # 稍小一点，避免重叠
                start_angle=normal_reverse_angle,
                angle=-phi_angle if red_ray_dir[1] >= 0 else phi_angle,
                arc_center=intersection_point,
                color=BLACK,
                stroke_width=STROKE_WIDTH_THICK
            )
            
            # phi 标签位置：右下方向，避免和图像重合
            # phi 角是从法线反方向到红色光线的角度，标签放在右下
            # phi 标签位置：右下方向，避免和图像重合
            # phi 角是从法线反方向到红色光线的角度，标签放在右下
            phi_mid_angle = normal_reverse_angle - phi_angle / 2
            # 调整位置：向右下移动更多，避免重合
            # 使用右下方向（约 -45 度，即 -PI/4）
            phi_offset_angle = -PI / 4  # 右下方向（-45度）
            phi_pos = intersection_point + LABEL_POSITION_OFFSET * 1.5 * np.array([np.cos(phi_offset_angle), np.sin(phi_offset_angle), 0])
            phi_label = Text("φ", font_size=FONT_SIZE_MEDIUM, color=BLACK)
            phi_label.move_to(phi_pos)
        
        # 第二步：在原位置添加法线和角度标记
        annotation_group = VGroup(normal_line, theta_arc, theta_label)
        if phi_arc is not None and phi_label is not None:
            annotation_group.add(phi_arc, phi_label)
        self.add(annotation_group)
        self.wait(1)
        
        # 第三步：将整个场景移动到交点区域并放大（摄像机移动效果）
        # 将所有场景元素组成一个组，作为整体移动和缩放
        all_scene_elements = VGroup(
            arc, AB, BC,
            label_A, label_B, label_C,
            fixed_incident_group,
            annotation_group
        )
        
        # 计算需要移动的偏移量（将交点intersection_point移动到画面中心ORIGIN）
        offset = ORIGIN - intersection_point
        
        # 将整个场景作为一个整体移动和放大（就像摄像机移动）
        # 先移动到中心，然后以中心为基准放大
        self.play(
            all_scene_elements.animate.shift(offset),
            run_time=1
        )
        # 然后以ORIGIN为中心放大
        self.play(
            all_scene_elements.animate.scale(ZOOM_FACTOR, about_point=ORIGIN),
            run_time=1
        )
        
        # 在右侧添加公式（n_air sin θ = n_glass sin φ 等）
        arc_formula_group = create_arc_formula_group()
        if arc_formula_group:
            self.play(FadeIn(arc_formula_group), run_time=1)
        
        self.wait(2)
