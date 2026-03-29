import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

# 设置 Matplotlib 支持中文
plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

st.set_page_config(page_title="工程分析模块化系统", layout="wide")


# ============================================================
# 模块一：数据处理模块 (Data Processing Module)
# ============================================================

def load_and_process_data(uploaded_file):
    """
    数据处理模块：读取CSV文件并自动识别distance和displacement列

    Parameters:
        uploaded_file: Streamlit上传的文件对象

    Returns:
        DataFrame: 包含distance和displacement两列的DataFrame
        None: 如果处理失败
    """
    try:
        # 读取CSV，使用正则表达式匹配一个或多个空白字符作为分隔符
        df = pd.read_csv(uploaded_file, sep=r'\s+', engine='python')

        # 检查是否至少有两列
        if len(df.columns) < 2:
            st.error("CSV文件需要至少包含两列数据")
            return None

        # 自动识别列：第一列为distance，第二列为displacement
        processed_df = pd.DataFrame({
            'distance': pd.to_numeric(df.iloc[:, 0], errors='coerce'),
            'displacement': pd.to_numeric(df.iloc[:, 1], errors='coerce')
        })

        # 删除NaN值
        processed_df = processed_df.dropna()

        if len(processed_df) == 0:
            st.error("数据转换失败，请检查CSV文件格式")
            return None

        return processed_df

    except Exception as e:
        st.error(f"数据读取错误: {str(e)}")
        return None


# ============================================================
# 模块二：数值分析模块 (Numerical Analysis Module)
# ============================================================

def analyze_path_data(df):
    """
    数值分析模块：对路径位移数据进行深度分析

    Parameters:
        df: DataFrame，包含distance和displacement列

    Returns:
        dict: 包含以下字段的分析结果
            - max_value: 最大位移值
            - max_position: 最大位移对应的位置
            - is_multi_peak: 是否多峰 (True/False)
            - num_peaks: 峰值数量
            - is_smooth: 是否平滑 (True/False)
    """
    if df is None or len(df) == 0:
        return None

    distance = df['distance'].values
    displacement = df['displacement'].values

    # 1. 计算最大值和对应位置
    max_idx = np.argmax(displacement)
    max_value = float(displacement[max_idx])
    max_position = float(distance[max_idx])

    # 2. 峰值检测（使用scipy的find_peaks）
    min_prominence = (np.max(displacement) - np.min(displacement)) * 0.05
    peaks, properties = find_peaks(displacement, prominence=min_prominence)

    num_peaks = len(peaks)
    is_multi_peak = num_peaks > 1

    # 3. 平滑度检测
    if len(displacement) > 3:
        second_derivative = np.diff(displacement, n=2)
        smoothness_metric = np.std(second_derivative)
        threshold = np.std(displacement) * 0.1
        is_smooth = smoothness_metric < threshold
    else:
        is_smooth = True

    return {
        "max_value": float(max_value),
        "max_position": float(max_position),
        "is_multi_peak": bool(is_multi_peak),
        "num_peaks": int(num_peaks),
        "is_smooth": bool(is_smooth)
    }


# ============================================================
# 模块三：结果结构化模块 (Result Structuring Module)
# ============================================================

def structure_analysis_results(analysis_result):
    """
    结果结构化模块：将分析结果组织为结构化字典

    Parameters:
        analysis_result: analyze_path_data函数返回的分析结果字典

    Returns:
        dict: 格式化的结构化结果字典
    """
    if analysis_result is None:
        return {
            "max_value": None,
            "max_position": None,
            "num_peaks": None,
            "is_smooth": None,
            "trend": "分析失败"
        }

    # 构建符合要求的结构化结果
    structured_result = {
        "max_value": analysis_result["max_value"],
        "max_position": analysis_result["max_position"],
        "num_peaks": analysis_result["num_peaks"],
        "is_smooth": analysis_result["is_smooth"],
        "trend": "多峰波动" if analysis_result["is_multi_peak"] else "单峰"
    }

    return structured_result


# ============================================================
# 模块四：工程上下文输入模块 (Engineering Context Input Module)
# ============================================================

def render_context_input():
    """
    工程上下文输入模块：渲染侧边栏的上下文输入表单

    Returns:
        dict: 包含用户输入的工程上下文信息
    """
    context = {}

    with st.sidebar:
        st.header("工程上下文信息")

        # 结构类别选择
        context["structure_type"] = st.selectbox(
            "结构类别",
            ["线性构件", "板壳结构", "实体结构", "组合结构", "自定义"]
        )

        if context["structure_type"] == "自定义":
            context["structure_type_custom"] = st.text_input("自定义结构类别")

        # 材料输入
        context["material"] = st.selectbox(
            "材料类型",
            ["钢", "铝", "混凝土", "自定义"]
        )

        if context["material"] == "自定义":
            context["material_custom"] = st.text_input("自定义材料")

        # 边界条件
        context["boundary"] = st.selectbox(
            "边界条件",
            ["固定", "简支", "自由", "混合约束", "自定义"]
        )

        if context["boundary"] == "自定义":
            context["boundary_custom"] = st.text_input("自定义边界条件")

        st.markdown("---")

        # 文本输入区域
        context["structure_name"] = st.text_input("结构名称", "未命名结构")
        context["geometry_desc"] = st.text_area("几何/构型描述", "请描述结构的几何特征...")
        context["path_description"] = st.text_area("关注路径说明", "请说明该路径的位置和意义...")
        context["analysis_goal"] = st.text_area("分析目标", "请描述本次分析的目的...")

    return context


def display_context_info(context):
    """
    在主页面显示用户输入的工程上下文信息

    Parameters:
        context: 工程上下文字典
    """
    st.subheader("🏗️ 工程上下文信息")

    # 获取实际显示值（处理自定义情况）
    structure = context.get("structure_type_custom", context["structure_type"]) \
        if context["structure_type"] == "自定义" else context["structure_type"]
    material = context.get("material_custom", context["material"]) \
        if context["material"] == "自定义" else context["material"]
    boundary = context.get("boundary_custom", context["boundary"]) \
        if context["boundary"] == "自定义" else context["boundary"]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"**结构类别：** {structure}")
        st.markdown(f"**结构名称：** {context.get('structure_name', '未命名')}")

    with col2:
        st.markdown(f"**材料：** {material}")
        st.markdown(f"**边界条件：** {boundary}")

    with col3:
        st.markdown(f"**分析目标：** {context.get('analysis_goal', '未填写')[:30]}...")

    # 详细信息展开
    with st.expander("查看完整上下文信息"):
        st.markdown(f"**几何/构型描述：** {context.get('geometry_desc', '未填写')}")
        st.markdown(f"**关注路径说明：** {context.get('path_description', '未填写')}")


# ============================================================
# 模块五：工程解释输出模块 (Engineering Text Generation Module)
# ============================================================

def generate_engineering_text(result, context=None):
    """
    工程解释输出模块：结合数值结果和工程上下文生成自然语言分析

    Parameters:
        result: 结构化分析结果字典
        context: 工程上下文信息字典（可选）

    Returns:
        str: 工程分析报告
    """
    if result is None or result.get("max_value") is None:
        return "分析数据不足，无法生成工程报告。"

    max_val = result["max_value"]
    max_pos = result["max_position"]
    num_peaks = result["num_peaks"]
    is_smooth = result["is_smooth"]

    # 获取上下文信息
    structure = "该结构"
    material = ""
    path_desc = ""

    if context:
        structure = context.get("structure_type_custom", context.get("structure_type", "该结构"))
        if structure == "自定义":
            structure = context.get("structure_type_custom", "该结构")

        material = context.get("material_custom", context.get("material", ""))
        if material == "自定义":
            material = context.get("material_custom", "")

        path_desc = context.get("path_description", "")

    lines = []

    # 分析边界声明（放在最前面）
    lines.append("【分析边界声明】")
    lines.append("本分析仅基于路径位移CSV数据，未包含完整材料参数、载荷细节及全场应力信息。")
    lines.append("以下结论仅为趋势性判断和辅助参考，工程决策前建议结合完整有限元模型进一步验证。")
    lines.append("")  # 空行分隔
    lines.append("【数据分析结论】")
    lines.append(f"最大位移为 {max_val:.6f}，位于路径 {max_pos:.2f} 位置。")

    if num_peaks > 1:
        lines.append(f"检测到 {num_peaks} 个峰值，呈现多峰特征。")
    else:
        lines.append("位移分布呈单峰特征，变形较为均匀。")

    if not is_smooth:
        lines.append("位移曲线存在波动，局部变化率较大。")
    else:
        lines.append("位移曲线平滑，无明显局部突变。")

    lines.append("")  # 空行分隔

    # 第二部分：结合工程背景的解释
    lines.append("【工程背景分析】")

    # 根据结构类型调整描述
    structure_type = context.get("structure_type", "") if context else ""

    if num_peaks > 1:
        if structure_type == "线性构件":
            lines.append(f"该{structure}呈现多模态响应特征，可能存在局部屈曲或共振现象。")
        elif structure_type == "板壳结构":
            lines.append(f"该{structure}存在多峰变形，建议关注局部刚度不足区域。")
        elif structure_type == "拱形结构":
            lines.append(f"拱形结构在多峰状态下，建议关注反弯点位置的受力状态。")
        else:
            lines.append(f"该{structure}呈现多峰响应，可能存在刚度分布不均或约束异常，建议结合完整模型进一步确认。")
    else:
        lines.append(f"该{structure}变形分布相对均匀，整体刚度协调。")

    # 材料相关提示
    if material and not is_smooth:
        lines.append(f"对于{material}材料，非平滑位移曲线可能暗示局部进入非线性阶段，建议关注应力水平。")

    # 路径说明
    if path_desc:
        lines.append(f"在{path_desc[:50]}... 路径上，该位置变形较为显著。")

    lines.append("")  # 空行分隔

    # 第三部分：风险提示与优化建议（保守表达）
    lines.append("【风险提示与建议】")

    if not is_smooth:
        lines.append("• 位移曲线波动较大，建议进一步检查网格质量或边界约束设置。")
    if num_peaks > 2:
        lines.append("• 多峰特征显著，建议关注是否存在约束不足或局部失稳可能。")

    # 通用保守建议
    lines.append("• 建议结合完整有限元模型校核该区域的应力分布。")
    lines.append("• 若该位移水平接近设计限值，建议进行敏感性分析或优化支撑布置。")

    return "\n".join(lines)


# ============================================================
# Streamlit 主应用界面
# ============================================================

def main():
    """
    主应用函数
    """
    st.title("工程分析模块化系统")
    st.markdown("---")

    # ========== 工程上下文输入（始终显示） ==========
    context = render_context_input()

    # 侧边栏 - 数据上传
    with st.sidebar:
        st.markdown("---")
        st.header("数据上传")
        uploaded_file = st.file_uploader("上传 CSV 文件", type=["csv"])

        if uploaded_file is not None:
            st.success("文件上传成功")

    # 主区域
    if uploaded_file is not None:
        # ========== Step 1: 数据处理 ==========
        df = load_and_process_data(uploaded_file)

        if df is not None:
            # 显示工程上下文信息
            display_context_info(context)

            st.markdown("---")

            # 显示数据预览
            st.subheader("📋 数据预览")
            st.dataframe(df.head(20), use_container_width=True)

            # ========== Step 2: 数值分析 ==========
            analysis_result = analyze_path_data(df)

            # ========== Step 3: 结果结构化 ==========
            structured_result = structure_analysis_results(analysis_result)

            # ========== Step 4: 可视化展示 ==========

            # 使用metric显示关键指标
            if analysis_result:
                st.markdown("---")
                st.subheader("📈 关键指标")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        label="最大位移",
                        value=f"{analysis_result['max_value']:.6f}"
                    )

                with col2:
                    st.metric(
                        label="峰值位置",
                        value=f"{analysis_result['max_position']:.2f}"
                    )

            # 绘制路径位移曲线
            st.markdown("---")
            st.subheader("📊 路径位移曲线")

            fig, ax = plt.subplots(figsize=(12, 6))

            # 绘制主曲线
            ax.plot(df['distance'], df['displacement'],
                   linewidth=2, color='#0066cc', label='位移曲线')

            # 标记最大位移点
            if analysis_result:
                ax.scatter([analysis_result['max_position']],
                          [analysis_result['max_value']],
                          color='red', s=150, marker='*',
                          zorder=5, label='最大位移点')

            ax.set_xlabel("距离 (Distance)", fontsize=12)
            ax.set_ylabel("位移 (Displacement)", fontsize=12)
            ax.set_title("路径位移曲线", fontsize=14)
            ax.grid(True, linestyle='--', alpha=0.7)
            ax.legend(loc='best')

            st.pyplot(fig)

            # 显示结构化分析结果
            st.markdown("---")
            st.subheader("📋 结构化分析结果")
            st.json(structured_result)

            # 显示工程分析报告（结合上下文）
            st.markdown("---")
            st.subheader("📄 工程分析报告")
            engineering_report = generate_engineering_text(structured_result, context)
            st.write(engineering_report)

    else:
        # 未上传文件时的欢迎页面
        st.info("👈 请在左侧边栏填写工程上下文信息并上传 CSV 文件以开始分析")

        # 显示已输入的上下文信息
        display_context_info(context)

        st.markdown("""
        ### 使用说明

        本系统用于分析工程路径位移数据，采用模块化设计：

        **模块架构：**
        1. **数据处理模块** - 读取CSV并自动识别列
        2. **数值分析模块** - 计算峰值、平滑度等指标
        3. **结果结构化模块** - 组织标准化输出字典
        4. **工程上下文模块** - 收集结构背景信息
        5. **工程解释模块** - 生成结合背景的分析报告

        **数据格式要求：**
        - 文件格式：CSV
        - 数据分隔：空格或制表符
        - 列顺序：第一列为距离，第二列为位移
        """)


# 应用入口
if __name__ == "__main__":
    main()
