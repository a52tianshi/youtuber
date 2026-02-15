"""
公式渲染模块
处理 LaTeX 公式的创建和渲染
"""
from manim import *
from latex_utils import check_latex_available, create_tex_template
from config import FONT_SIZE_FORMULA, FORMULA_RIGHT_OFFSET


def create_formula_group():
    """
    创建公式组（使用 MathTex 或 Text 回退）
    
    Returns:
        VGroup: 包含所有公式的组
    """
    latex_cmd = check_latex_available()
    tex_template = create_tex_template()
    
    formula_group = None
    use_math_tex = False
    
    if latex_cmd:
        # 先测试一个简单的 MathTex 是否能工作
        try:
            test_tex = MathTex(r"\sin\alpha", font_size=FONT_SIZE_FORMULA, color=BLACK)
            print("DEBUG: Simple MathTex test successful")
            use_math_tex = True
        except Exception as e:
            print(f"DEBUG: Simple MathTex test failed: {e}")
            use_math_tex = False
        
        if use_math_tex:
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
                        MathTex(line, font_size=FONT_SIZE_FORMULA, color=BLACK, tex_template=tex_template) 
                        for line in formula_lines_en
                    ])
                else:
                    # 如果没有 tex_template，尝试默认模板
                    print("DEBUG: Using default MathTex template")
                    formula_group = VGroup(*[
                        MathTex(line, font_size=FONT_SIZE_FORMULA, color=BLACK) 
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
        formula_group = VGroup(*[Text(line, font_size=FONT_SIZE_FORMULA // 1.2, color=BLACK) for line in formula_lines])
        formula_group.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    
    # 设置位置（避免和 beta 字符重合，更靠右）
    if formula_group:
        formula_group.shift(RIGHT * FORMULA_RIGHT_OFFSET)
        # 垂直居中（不向上偏移）
    
    return formula_group


def create_arc_formula_group():
    """
    创建圆弧交点场景的公式组（n_air sin θ = n_glass sin φ 等）
    
    Returns:
        VGroup: 包含所有公式的组
    """
    latex_cmd = check_latex_available()
    tex_template = create_tex_template()
    
    formula_group = None
    use_math_tex = False
    
    if latex_cmd:
        try:
            test_tex = MathTex(r"\sin\theta", font_size=FONT_SIZE_FORMULA, color=BLACK)
            use_math_tex = True
        except Exception:
            use_math_tex = False
        
        if use_math_tex:
            try:
                formula_lines = [
                    r"n_{\text{air}}\sin\theta = n_{\text{glass}}\sin\phi",
                    r"n_{\text{glass}} = \sqrt{3}",
                    r"n_{\text{air}} = 1",
                    r"\sin\phi = \frac{n_{\text{air}}}{n_{\text{glass}}} \sin\theta",
                    r"\sin\phi = \frac{1}{\sqrt{3}} \sin\theta",
                ]
                if tex_template:
                    formula_group = VGroup(*[
                        MathTex(line, font_size=FONT_SIZE_FORMULA, color=BLACK, tex_template=tex_template)
                        for line in formula_lines
                    ])
                else:
                    formula_group = VGroup(*[
                        MathTex(line, font_size=FONT_SIZE_FORMULA, color=BLACK)
                        for line in formula_lines
                    ])
                formula_group.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            except Exception:
                use_math_tex = False
    
    if not use_math_tex or formula_group is None:
        formula_lines = [
            "n_air sin θ = n_glass sin φ",
            "n_glass = √3",
            "n_air = 1",
            "sin φ = (n_air/n_glass) sin θ",
            "sin φ = (1/√3) sin θ",
        ]
        formula_group = VGroup(*[Text(line, font_size=FONT_SIZE_FORMULA // 1.2, color=BLACK) for line in formula_lines])
        formula_group.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    
    if formula_group:
        formula_group.shift(RIGHT * FORMULA_RIGHT_OFFSET)
    
    return formula_group
