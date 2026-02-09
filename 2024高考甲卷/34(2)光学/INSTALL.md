# Manim 安装说明

## 系统依赖

在安装 manim 之前，**必须先安装系统依赖**。在 macOS 上，使用 Homebrew：

```bash
brew install cairo pkg-config
```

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
