"""
运行山西智慧文旅AI智能体
使用方法：python run_intelligent_agent.py
"""

import streamlit as st
import sys
import os
from pathlib import Path

# 确保可以导入src模块
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

def main():
    """主函数"""
    # 设置页面配置
    st.set_page_config(
        page_title="山西智慧文旅AI智能体",
        page_icon="🏞️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 导入智能体主类
    try:
        from src.main_intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        agent.run()
    except ImportError as e:
        st.error(f"导入模块失败: {e}")
        st.info("请确保已安装所有必要的依赖包：")
        st.code("""
pip install streamlit plotly pandas numpy
        """)

if __name__ == "__main__":
    main()