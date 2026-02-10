from manim import *
import numpy as np
import subprocess
import shutil
import os

# 配置画布大小为 1.5 倍
config.frame_width = 14.4  # 默认 8，1.5倍 = 12，但为了更宽，设为 14.4
config.frame_height = 8.1  # 默认 4.5，1.5倍 = 6.75，设为 8.1

class OpticalAnimation(Scene):
    # 几何参数
    RADIUS = 3.0  # 半径 R
    B_POINT_X = 2.0  # B点x坐标
    B_POINT_Y = -1.0  # B点y坐标
    
    def check_latex_available(self):
        """检查 LaTeX 编译器是否可用（Manim 只支持 pdflatex）"""
        # Manim 的 MathTex 只支持 pdflatex（需要 DVI 输出）
        # 优先检查 pdflatex
        if shutil.which('pdflatex'):
            print(f"DEBUG: Found LaTeX command 'pdflatex' in PATH")
            return 'pdflatex'
        
        # 也检查其他命令（虽然不能用于 MathTex，但可以用于其他用途）
        latex_commands = ['xelatex', 'lualatex']
        for cmd in latex_commands:
            if shutil.which(cmd):
                print(f"DEBUG: Found '{cmd}' but Manim MathTex only supports pdflatex")
                # 不返回，继续查找 pdflatex
        
        # 如果 PATH 中没有，检查常见的 LaTeX 安装位置（macOS）
        common_paths = [
            '/Library/TeX/texbin/pdflatex',
            '/Library/TeX/texbin/xelatex',
            '/usr/local/texlive/*/bin/*/pdflatex',
            '/usr/local/texlive/*/bin/*/xelatex',
        ]
        
        import glob
        for pattern in common_paths:
            matches = glob.glob(pattern)
            if matches:
                cmd_path = matches[0]
                cmd_name = cmd_path.split('/')[-1]
                print(f"DEBUG: Found LaTeX at {cmd_path}, but not in PATH")
                print(f"DEBUG: To fix, add to PATH: export PATH=\"/Library/TeX/texbin:$PATH\"")
                # 即使不在 PATH，也可以尝试直接使用
                if os.path.exists(cmd_path):
                    return cmd_name
        
        print("DEBUG: LaTeX not found. Please install LaTeX:")
        print("DEBUG: macOS: brew install --cask mactex")
        print("DEBUG: Or: brew install --cask basictex")
        return None
    
    def create_tex_template(self):
        """创建 LaTeX 模板（注意：Manim 的 MathTex 只支持 pdflatex，不支持 xelatex）"""
        try:
            # 尝试导入 TexTemplate
            try:
                from manim import TexTemplate
            except ImportError:
                # 某些版本的 Manim 可能路径不同
                from manim.mobject.text.tex_mobject import TexTemplate
            
            # Manim 的 MathTex 只支持 pdflatex（需要 DVI 输出）
            # xelatex 输出 PDF/XDV，不兼容
            if shutil.which('pdflatex'):
                template = TexTemplate()
                template.add_to_preamble(r"\usepackage{amsmath}")
                template.tex_compiler = "pdflatex"
                return template
        except Exception as e:
            print(f"Failed to create TexTemplate: {e}")
        return None
    
    # 动画参数
    H_START = 0.0  # h起始值
    H_PHASE1_END = 0.921  # 第一阶段h结束值（相对于R的比值）
    H_PHASE2_END = 0.92387953251  # 第二阶段h结束值（临界值，相对于R的比值）
    ANIMATION_TIME_PHASE1 = 4.0  # 第一阶段动画时间（秒）
    ANIMATION_TIME_PHASE2 = 5.0  # 第二阶段动画时间（秒）
    
    # 折射率
    N_AIR = 1.0  # 空气折射率
    N_GLASS = np.sqrt(3)  # 玻璃折射率
    
    # 样式参数
    STROKE_WIDTH_THICK = 3  # 粗线条宽度
    STROKE_WIDTH_THIN = 2  # 细线条宽度
    FONT_SIZE_LARGE = 36  # 大字体
    FONT_SIZE_MEDIUM = 32  # 中等字体
    LABEL_BUFF = 0.1  # 标签缓冲距离
    H_LABEL_BUFF = 0.2  # h标注缓冲距离
    
    # 光线参数
    INCIDENT_RAY_START_OFFSET = -1.0  # 入射光线起始位置偏移
    ARROW_TIP_LENGTH = 0.3  # 箭头长度
    RAY_EXTEND_LENGTH = 3.0  # 光线延伸长度
    
    # 标注参数
    H_LINE_X_OFFSET = -0.5  # h标注线x位置偏移
    H_LINE_BUFF = 0.05  # h标注线缓冲
    H_LINE_TIP_LENGTH = 0.15  # h标注线箭头长度
    
    # 放大视图参数
    ZOOM_FACTOR = 3.0  # 放大倍数
    NORMAL_LINE_LENGTH = 0.8  # 法线长度
    ARC_RADIUS = 0.3  # 角度弧半径
    LABEL_POSITION_OFFSET = 0.4  # 标签位置偏移
    DASH_LENGTH = 0.1  # 虚线长度
    
    # 数值阈值
    EPSILON_SMALL = 1e-6  # 小阈值
    EPSILON_TINY = 1e-10  # 极小阈值
    
    # 角度参数
    BETA_ANGLE = PI / 2  # beta角固定为90度
    BETA_MID_ANGLE = -PI / 4  # beta角标签位置（-45度）
    
    def construct(self):
        # 设置背景为白色
        self.camera.background_color = WHITE
        
        # 设置参数
        R = self.RADIUS
        B = np.array([self.B_POINT_X, self.B_POINT_Y, 0])  # B点坐标（圆心，右下角）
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
            stroke_width=self.STROKE_WIDTH_THICK
        )
        
        # 绘制AB边（水平底边）
        AB = Line(A, B, color=BLACK, stroke_width=self.STROKE_WIDTH_THICK)
        
        # 绘制BC边（垂直右边）
        BC = Line(B, C, color=BLACK, stroke_width=self.STROKE_WIDTH_THICK)
        
        # 标注点A、B、C
        label_A = Text("A", font_size=self.FONT_SIZE_LARGE, color=BLACK).next_to(A, DOWN+LEFT, buff=self.LABEL_BUFF)
        label_B = Text("B", font_size=self.FONT_SIZE_LARGE, color=BLACK).next_to(B, DOWN+RIGHT, buff=self.LABEL_BUFF)
        label_C = Text("C", font_size=self.FONT_SIZE_LARGE, color=BLACK).next_to(C, UP+RIGHT, buff=self.LABEL_BUFF)
        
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
            ray_start = np.array([A[0] + self.INCIDENT_RAY_START_OFFSET, ray_y, 0])  # 从左侧开始
            
            # 使用Line和Arrowhead创建带箭头的线
            incident_ray_line = Line(ray_start, intersection_point, color=BLUE, stroke_width=self.STROKE_WIDTH_THICK)
            arrow_tip = Arrow(
                intersection_point - self.ARROW_TIP_LENGTH*RIGHT, intersection_point,
                color=BLUE,
                stroke_width=self.STROKE_WIDTH_THICK,
                buff=0,
                max_tip_length_to_length_ratio=1.0,
                max_stroke_width_to_length_ratio=10
            )
            incident_ray = VGroup(incident_ray_line, arrow_tip)
            
            # 计算折射光线
            # 折射率：n1 = 1（空气），n2 = √3（玻璃）
            n1 = self.N_AIR
            n2 = self.N_GLASS
            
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
                if abs(refracted_dir[0]) > self.EPSILON_SMALL:  # 避免除零
                    t = (B[0] - intersection_point[0]) / refracted_dir[0]
                    if t > 0:  # 确保是向前延伸
                        refracted_end = intersection_point + refracted_dir * t
                        # 检查y坐标是否在BC边的范围内（B[1]到C[1]之间）
                        if B[1] <= refracted_end[1] <= C[1]:
                            # 交点在BC边上
                            red_ray_hits_bc = True
                        else:
                            # 如果不在BC边范围内，检查是否接近BC边端点
                            if abs(refracted_end[0] - B[0]) < self.EPSILON_SMALL:
                                # 使用BC边的端点
                                if refracted_end[1] < B[1]:
                                    refracted_end = np.array([B[0], B[1], 0])
                                else:
                                    refracted_end = np.array([B[0], C[1], 0])
                                red_ray_hits_bc = True
                            else:
                                # 如果不在BC边上，使用足够远的点
                                refracted_end = intersection_point + refracted_dir * self.RAY_EXTEND_LENGTH
                    else:
                        # 如果t <= 0，说明折射光线不指向BC边，使用足够远的点
                        refracted_end = intersection_point + refracted_dir * self.RAY_EXTEND_LENGTH
                else:
                    # 如果refracted_dir[0]接近0，折射光线几乎垂直，延伸到BC边
                    refracted_end = np.array([B[0], intersection_point[1] + refracted_dir[1] * self.RAY_EXTEND_LENGTH, 0])
                    # 限制在BC边范围内
                    refracted_end[1] = np.clip(refracted_end[1], B[1], C[1])
                    if B[1] <= refracted_end[1] <= C[1]:
                        red_ray_hits_bc = True
                
                refracted_ray_line = Line(intersection_point, refracted_end, color=RED, stroke_width=self.STROKE_WIDTH_THICK)
                refracted_arrow = Arrow(
                    refracted_end - self.ARROW_TIP_LENGTH*refracted_dir, refracted_end,
                    color=RED,
                    stroke_width=self.STROKE_WIDTH_THICK,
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
                    n1_bc = self.N_GLASS
                    n2_bc = self.N_AIR
                    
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
                        incident_tangent_bc = incident_tangent_bc / (np.linalg.norm(incident_tangent_bc) + self.EPSILON_TINY)
                        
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
                        exit_length = self.RAY_EXTEND_LENGTH
                        exit_end = refracted_end + exit_dir * exit_length
                        
                        exit_ray_line = Line(refracted_end, exit_end, color=GREEN, stroke_width=self.STROKE_WIDTH_THICK)
                        exit_arrow = Arrow(
                            exit_end - self.ARROW_TIP_LENGTH*exit_dir, exit_end,
                            color=GREEN,
                            stroke_width=self.STROKE_WIDTH_THICK,
                            buff=0,
                            max_tip_length_to_length_ratio=1.0,
                            max_stroke_width_to_length_ratio=10
                        )
                        exit_ray = VGroup(exit_ray_line, exit_arrow)
                else:
                    # 红色光线没有到达BC边，不绘制第三条线
                    exit_ray = VGroup()
            
            # 标注h的垂直线段（从AB到光线）
            h_line_x = A[0] + self.H_LINE_X_OFFSET  # 标注线的x位置
            h_line_start = np.array([h_line_x, B[1], 0])  # AB边上的点
            h_line_end = np.array([h_line_x, ray_y, 0])  # 光线上的点
            
            # 使用DoubleArrow创建双向箭头
            h_line = DoubleArrow(
                h_line_start, h_line_end,
                color=BLACK,
                stroke_width=self.STROKE_WIDTH_THIN,
                buff=self.H_LINE_BUFF,
                tip_length=self.H_LINE_TIP_LENGTH
            )
            
            # h标注文字：显示 h = (h/R) R
            h_ratio = h_value / R
            h_label = Text(f"h = {h_ratio:.3f} R", font_size=self.FONT_SIZE_MEDIUM, color=BLACK)
            h_label.next_to(h_line, LEFT, buff=self.H_LABEL_BUFF)
            
            return VGroup(incident_ray, refracted_ray, exit_ray, h_line, h_label)
        
        # 创建动画：h从H_START到H_PHASE2_END*R
        h_tracker = ValueTracker(self.H_START)
        
        # 创建可更新的入射光线组
        incident_group = always_redraw(
            lambda: create_incident_ray(h_tracker.get_value())
        )
        
        self.add(incident_group)
        
        # 第一部分：h从0增加到H_PHASE1_END*R，正常速度
        self.play(
            h_tracker.animate.set_value(self.H_PHASE1_END * R),
            run_time=self.ANIMATION_TIME_PHASE1,
            rate_func=linear
        )
        
        # 第二部分：h从H_PHASE1_END*R增加到临界值H_PHASE2_END*R
        self.play(
            h_tracker.animate.set_value(self.H_PHASE2_END * R),
            run_time=self.ANIMATION_TIME_PHASE2,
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
            n1 = self.N_AIR
            n2 = self.N_GLASS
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
                if abs(refracted_dir[0]) > self.EPSILON_SMALL:
                    t = (B[0] - intersection_point[0]) / refracted_dir[0]
                    if t > 0:
                        bc_intersection = intersection_point + refracted_dir * t
                        bc_intersection[1] = np.clip(bc_intersection[1], B[1], C[1])
                        bc_intersection[0] = B[0]  # 确保在BC边上
                        
                        # 创建放大区域
                        zoom_factor = self.ZOOM_FACTOR
                        # 法线与BC的交点就是bc_intersection
                        intersection_point_bc = bc_intersection.copy()
                        
                        # 计算绿色光线方向（如果存在）
                        bc_normal = np.array([1, 0, 0])
                        incident_dir_bc = refracted_dir
                        cos_incident_bc = np.dot(incident_dir_bc, -bc_normal)
                        sin_incident_bc = np.sqrt(max(0, 1 - cos_incident_bc**2))
                        n1_bc = self.N_GLASS
                        n2_bc = self.N_AIR
                        sin_refracted_bc = (n1_bc / n2_bc) * sin_incident_bc
                        
                        if sin_refracted_bc <= 1:
                            cos_refracted_bc = np.sqrt(max(0, 1 - sin_refracted_bc**2))
                            incident_tangent_bc = np.array([0, incident_dir_bc[1], 0])
                            if np.linalg.norm(incident_tangent_bc) > self.EPSILON_TINY:
                                incident_tangent_bc = incident_tangent_bc / np.linalg.norm(incident_tangent_bc) * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                            refracted_tangent_bc = (n1_bc / n2_bc) * incident_tangent_bc * np.linalg.norm(np.array([0, incident_dir_bc[1], 0]))
                            refracted_normal_bc = cos_refracted_bc * bc_normal
                            exit_dir = refracted_tangent_bc + refracted_normal_bc
                            exit_length_dir = np.linalg.norm(exit_dir)
                            if exit_length_dir > 0:
                                exit_dir = exit_dir / exit_length_dir
                            
                            # 第一步：在原位置添加法线和角度标记
                            # 绘制法线（虚线，过交点intersection_point_bc，垂直于BC边）
                            normal_length_line = self.NORMAL_LINE_LENGTH
                            normal_start = intersection_point_bc - bc_normal * normal_length_line
                            normal_end = intersection_point_bc + bc_normal * normal_length_line
                            normal_line = DashedLine(normal_start, normal_end, color=BLACK, stroke_width=self.STROKE_WIDTH_THICK, dash_length=self.DASH_LENGTH)
                            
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
                            arc_radius = self.ARC_RADIUS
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
                                stroke_width=self.STROKE_WIDTH_THICK
                            )
                            # beta角弧：从法线方向（向右，角度0）到90度（垂直向下）
                            # beta角固定为90度
                            green_arc = Arc(
                                radius=arc_radius,
                                start_angle=0,  # 法线方向（向右）
                                angle=-self.BETA_ANGLE,  # 90度（垂直向下）
                                arc_center=intersection_point_bc,
                                color=BLACK,
                                stroke_width=self.STROKE_WIDTH_THICK
                            )
                            
                            # 标注角度（以intersection_point_bc为中心）
                            alpha_label = Text("α", font_size=self.FONT_SIZE_MEDIUM, color=BLACK)
                            # alpha角弧从PI开始，如果顺时针旋转-alpha_angle，中点角度是PI - alpha_angle/2
                            # 如果逆时针旋转alpha_angle，中点角度是PI + alpha_angle/2
                            if red_ray_dir[1] > 0:
                                alpha_mid_angle = PI - alpha_angle / 2  # 顺时针，中点在上方
                            else:
                                alpha_mid_angle = PI + alpha_angle / 2  # 逆时针，中点在下方
                            alpha_pos = intersection_point_bc + self.LABEL_POSITION_OFFSET * np.array([np.cos(alpha_mid_angle), np.sin(alpha_mid_angle), 0])
                            alpha_label.move_to(alpha_pos)
                            
                            beta_label = Text("β", font_size=self.FONT_SIZE_MEDIUM, color=BLACK)
                            # beta角固定为90度，标签放在-45度位置（90度角弧的中点，右下方向）
                            beta_mid_angle = self.BETA_MID_ANGLE  # -45度（右下方向）
                            beta_pos = intersection_point_bc + self.LABEL_POSITION_OFFSET * np.array([np.cos(beta_mid_angle), np.sin(beta_mid_angle), 0])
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
                            
                            # 在右侧添加公式
                            # 检查 LaTeX 是否可用
                            latex_cmd = self.check_latex_available()
                            print(f"DEBUG: LaTeX command found: {latex_cmd}")
                            
                            formula_group = None
                            use_math_tex = False
                            
                            if latex_cmd:
                                # 先测试一个简单的 MathTex 是否能工作
                                try:
                                    test_tex = MathTex(r"\sin\alpha", font_size=24, color=BLACK)
                                    print("DEBUG: Simple MathTex test successful")
                                    use_math_tex = True
                                except Exception as e:
                                    print(f"DEBUG: Simple MathTex test failed: {e}")
                                    use_math_tex = False
                                
                                if use_math_tex:
                                    # 先尝试使用中文公式
                                    tex_template = self.create_tex_template()
                                    
                                    # 确保有基本的 tex_template（包含 amsmath）
                                    if not tex_template:
                                        try:
                                            from manim import TexTemplate
                                            tex_template = TexTemplate()
                                            tex_template.add_to_preamble(r"\usepackage{amsmath}")
                                            # 只使用 pdflatex（Manim 唯一支持）
                                            tex_template.tex_compiler = "pdflatex"
                                        except:
                                            pass
                                    
                                    try:
                                        # 使用英文公式：glass 和 air
                                        formula_lines_en = [
                                            r"n_{\text{glass}}\sin\alpha = n_{\text{air}}\sin\beta",
                                            r"n_{\text{glass}} = \sqrt{3}",
                                            r"n_{\text{air}} = 1",
                                            r"\sin\beta = 1",
                                            r"\sin\alpha = \frac{n_{\text{air}}}{n_{\text{glass}}} \sin\beta",
                                            r"\sin\alpha = \frac{1}{\sqrt{3}}"
                                        ]
                                        # 使用 tex_template
                                        if tex_template:
                                            print(f"DEBUG: Using tex_template with compiler: {tex_template.tex_compiler}")
                                            formula_group = VGroup(*[
                                                MathTex(line, font_size=48, color=BLACK, tex_template=tex_template) 
                                                for line in formula_lines_en
                                            ])
                                        else:
                                            # 如果没有 tex_template，尝试默认模板
                                            print("DEBUG: Using default MathTex template")
                                            formula_group = VGroup(*[
                                                MathTex(line, font_size=48, color=BLACK) 
                                                for line in formula_lines_en
                                            ])
                                        formula_group.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
                                        print("DEBUG: Successfully created MathTex formulas (English: glass/air)")
                                    except Exception as e:
                                        print(f"DEBUG: MathTex creation failed: {e}")
                                        import traceback
                                        traceback.print_exc()
                                        use_math_tex = False
                            
                            # 如果 MathTex 失败或不可用，使用 Text（使用英文）
                            if not use_math_tex or formula_group is None:
                                print("DEBUG: Using Text fallback for formulas (English: glass/air)")
                                # 使用英文版本：glass 和 air
                                formula_lines = [
                                    "n_glass sin α = n_air sin β",
                                    "n_glass = √3",
                                    "n_air = 1",
                                    "sin β = 1",
                                    "sin α = (n_air/n_glass) sin β",
                                    "sin α = 1/√3"
                                ]
                                formula_group = VGroup(*[Text(line, font_size=40, color=BLACK) for line in formula_lines])
                                formula_group.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
                            
                            # 设置位置（调整：避免和 beta 字符重合，更靠右）
                            if formula_group:
                                # 向右移动更多，避免和 beta 字符重合
                                formula_group.shift(RIGHT * 4.0)
                                # 垂直居中（不向上偏移）
                                # formula_group.shift(UP * (formula_group.get_height() / 2))  # 移除这行，保持垂直居中
                            
                            # 显示公式
                            self.play(FadeIn(formula_group), run_time=1)
                            self.wait(3)
        
        # # 第三部分：h慢慢减小，直到绿色出射光线刚好出现(废弃)
        # # 从0.925R减小到0.923R（临界值），让绿色光线出现
        # self.play(
        #     h_tracker.animate.set_value(0.9238795325 * R),
        #     run_time=5,  # 5秒，慢慢减小
        #     rate_func=linear
        # )
        
        self.wait(1)
