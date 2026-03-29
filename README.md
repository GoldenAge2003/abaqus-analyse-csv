# Engineering Analysis Modular System

A Streamlit-based engineering path displacement data analysis tool, designed as a foundation for future AI Agent integration.

[中文说明](#中文说明)

## Features

- **Data Processing Module**: Automatically reads CSV files and identifies distance/displacement columns
- **Numerical Analysis Module**: Peak detection, smoothness analysis, multi-peak identification
- **Result Structuring Module**: Standardized output in dictionary format
- **Engineering Context Module**: Input structural background information including type, material, and boundary conditions
- **Engineering Interpretation Module**: Generates natural language engineering analysis reports

## Screenshots

![Engineering Analysis Dashboard](docs/screenshot1.png)

*Main interface showing data preview, path displacement curve, key metrics, and engineering analysis report*

![Structured Analysis Results](docs/screenshot2.png)

*Structured analysis results in JSON format with engineering context information*

![Engineering Analysis Report](docs/screenshot3.png)

*Engineering analysis report with boundary statement, data analysis conclusions, and risk suggestions*

## Installation & Usage

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# Or: venv\Scripts\activate  # Windows

# Install dependencies
pip install streamlit pandas numpy matplotlib scipy

# Run
streamlit run app.py
```

## Data Format

CSV file with space or tab delimiter:
- Column 1: distance
- Column 2: displacement

## Project Structure

```
.
├── app.py                       # Main application
├── example_displacement.csv     # Sample data (main example)
├── requirements.txt             # Python dependencies
├── LICENSE                      # MIT License
├── docs/                        # Documentation and screenshots
│   ├── screenshot1.png          # Main interface screenshot
│   ├── screenshot2.png          # Structured results screenshot
│   ├── screenshot3.png          # Analysis report screenshot
│   └── README.md
├── .gitignore
└── README.md
```

## Tech Stack

- Python 3.12+
- Streamlit
- Pandas / NumPy
- Matplotlib
- SciPy

## License

MIT

---

## 中文说明

### 功能特性

- **数据处理模块**: 自动读取 CSV 并识别 distance/displacement 列
- **数值分析模块**: 峰值检测、平滑度分析、多峰识别
- **结果结构化模块**: 标准化输出字典格式
- **工程上下文模块**: 结构类别、材料、边界条件等背景信息输入
- **工程解释模块**: 生成自然语言工程分析报告

### 界面截图

![工程分析仪表盘](docs/screenshot1.png)

*主界面展示：数据预览、路径位移曲线、关键指标和工程分析报告*

![结构化分析结果](docs/screenshot2.png)

*JSON格式的结构化分析结果与工程上下文信息*

![工程分析报告](docs/screenshot3.png)

*包含分析边界声明、数据结论和风险建议的工程分析报告*

### 安装与运行

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install streamlit pandas numpy matplotlib scipy

# 运行
streamlit run app.py
```

### 数据格式

CSV 文件，空格或制表符分隔：
- 第一列: distance (距离)
- 第二列: displacement (位移)

### 技术栈

- Python 3.12+
- Streamlit
- Pandas / NumPy
- Matplotlib
- SciPy
