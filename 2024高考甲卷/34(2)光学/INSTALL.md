# Manim 安装说明

## 系统依赖

在安装 manim 之前，**必须先安装系统依赖**。在 macOS 上，使用 Homebrew：

```bash
brew install cairo pkg-config
```

### LaTeX 支持（用于 MathTex 渲染数学公式）

如果要使用 `MathTex` 渲染 LaTeX 数学公式（推荐），需要安装 LaTeX 编译器：

**macOS:**
```bash
# 安装 MacTeX（完整版，包含所有 LaTeX 包，约 4GB）
brew install --cask mactex

# 或者安装 BasicTeX（精简版，约 100MB，需要时再安装包）
brew install --cask basictex
# 如果使用 BasicTeX，可能需要安装额外包：
sudo tlmgr update --self
sudo tlmgr install ctex amsmath
```

**验证 LaTeX 安装：**
```bash
# 检查 LaTeX 编译器是否可用
which pdflatex
which xelatex
which lualatex
```

**注意：**
- 如果未安装 LaTeX，代码会自动回退到使用 `Text` 显示公式（纯文本）
- 安装 LaTeX 后，`MathTex` 可以正确渲染数学公式
- 对于中文公式，推荐使用 XeLaTeX（`xelatex`）

如果没有安装 Homebrew，请先安装：
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 常见错误

如果安装时遇到以下错误：
```
Did not find pkg-config by name 'pkg-config'
Found pkg-config: NO
Run-time dependency cairo found: NO
ERROR: Dependency lookup for cairo with method 'pkgconfig' failed
```

**解决方法**：必须先安装系统依赖 `cairo` 和 `pkg-config`，然后重新安装 Python 包。

## Python 环境设置

1. 创建虚拟环境（已完成）：
```bash
python3 -m venv venv
```

2. 激活虚拟环境：
```bash
source venv/bin/activate
```

3. 升级 pip：
```bash
pip install --upgrade pip
```

4. 安装依赖（使用 pip3）：
```bash
pip3 install -r requirements.txt
```

或者直接安装 manim：
```bash
pip3 install manim
```

## 验证安装

安装完成后，可以运行以下命令验证：
```bash
manim --version
```
