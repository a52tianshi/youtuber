# 光学动画项目 - 重构版本

## 项目结构

```
.
├── main.py                 # 主场景文件（原版本，保留兼容性）
├── main_refactored.py      # 重构版本（使用模块化设计）
├── config.py               # 配置常量文件
├── latex_utils.py          # LaTeX 工具函数
├── ray_calculator.py       # 光线计算模块
├── scene_builder.py        # 场景构建模块
├── formula_renderer.py     # 公式渲染模块
├── solution.tex            # LaTeX 公式文件
├── question.md             # 题目描述
├── graph.svg              # SVG 示意图
├── requirements.txt       # Python 依赖
└── INSTALL.md            # 安装说明
```

## 模块说明

### config.py
包含所有配置常量：
- 几何参数（半径、坐标等）
- 动画参数（时间、h值等）
- 样式参数（字体、线条宽度等）
- 物理参数（折射率等）

### latex_utils.py
LaTeX 相关工具函数：
- `check_latex_available()`: 检查 LaTeX 编译器是否可用
- `create_tex_template()`: 创建 LaTeX 模板

### ray_calculator.py
光线计算相关函数：
- `calculate_refraction()`: 计算折射光线方向
- `find_ray_intersection_with_line()`: 计算光线与直线的交点
- `find_ray_intersection_with_vertical_line()`: 计算光线与垂直线的交点

### scene_builder.py
场景构建函数：
- `create_static_elements()`: 创建静态图形元素（圆弧、线段、标签）

### formula_renderer.py
公式渲染函数：
- `create_formula_group()`: 创建公式组（使用 MathTex 或 Text 回退）

## 使用方法

### 运行原版本
```bash
python3 -m manim -pql main.py OpticalAnimation
```

### 运行重构版本（推荐）
```bash
python3 -m manim -pql main_refactored.py OpticalAnimation
```

## 代码改进

1. **模块化设计**：将代码拆分为多个模块，职责清晰
2. **配置集中管理**：所有常量集中在 `config.py`
3. **工具函数提取**：LaTeX、光线计算等功能独立成模块
4. **易于维护**：修改配置或功能时只需修改对应模块

## 未来改进

- [ ] 将 `create_incident_ray` 函数进一步重构，提取到 `ray_calculator.py`
- [ ] 将放大视图逻辑提取到独立模块
- [ ] 添加单元测试
- [ ] 添加更多文档注释
