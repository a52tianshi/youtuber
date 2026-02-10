"""
LaTeX 工具函数
处理 LaTeX 编译器的检测和模板创建
"""
import shutil
import os
import glob


def check_latex_available():
    """
    检查 LaTeX 编译器是否可用（Manim 只支持 pdflatex）
    
    Returns:
        str or None: 找到的 LaTeX 命令名称，如果未找到则返回 None
    """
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
    
    # 如果 PATH 中没有，检查常见的 LaTeX 安装位置（macOS）
    common_paths = [
        '/Library/TeX/texbin/pdflatex',
        '/Library/TeX/texbin/xelatex',
        '/usr/local/texlive/*/bin/*/pdflatex',
        '/usr/local/texlive/*/bin/*/xelatex',
    ]
    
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


def create_tex_template():
    """
    创建 LaTeX 模板（注意：Manim 的 MathTex 只支持 pdflatex，不支持 xelatex）
    
    Returns:
        TexTemplate or None: LaTeX 模板对象，如果创建失败则返回 None
    """
    try:
        # 尝试导入 TexTemplate
        try:
            from manim import TexTemplate
        except ImportError:
            # 某些版本的 Manim 可能路径不同
            from manim.mobject.text.tex_mobject import TexTemplate
        
        # Manim 的 MathTex 只支持 pdflatex（需要 DVI 输出）
        if shutil.which('pdflatex'):
            template = TexTemplate()
            template.add_to_preamble(r"\usepackage{amsmath}")
            template.tex_compiler = "pdflatex"
            return template
    except Exception as e:
        print(f"Failed to create TexTemplate: {e}")
    return None
