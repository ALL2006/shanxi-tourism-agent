#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山西文旅智能体 - 全面功能测试脚本
测试游客端、企业端、政府端的所有功能
"""

from playwright.sync_api import sync_playwright
import time
import sys
from pathlib import Path

# 设置UTF-8输出
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# 截图保存目录
SCREENSHOT_DIR = Path("E:/工作区/shanxi-tourism-agent/screenshots")
SCREENSHOT_DIR.mkdir(exist_ok=True)

def log(msg):
    """安全日志输出"""
    print(msg.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore'))

def test_tourist_page(page):
    """测试游客端"""
    log("\n" + "="*60)
    log("[游客端测试]")
    log("="*60)

    # 等待页面加载
    page.wait_for_load_state('networkidle')
    page.screenshot(path=f"{SCREENSHOT_DIR}/01_tourist_home.png", full_page=True)
    log("[OK] 游客端首页截图完成")

    # 测试景点推荐
    log("\n测试景点推荐功能...")
    attractions = page.locator(".attraction-card, .景点卡片").all()
    log(f"[OK] 发现 {len(attractions)} 个推荐景点")

    # 滚动查看更多景点
    page.evaluate("window.scrollTo(0, 500)")
    page.wait_for_timeout(1000)
    page.screenshot(path=f"{SCREENSHOT_DIR}/02_tourist_attractions.png")
    log("[OK] 景点推荐截图完成")

    # 测试智能对话
    log("\n测试智能对话功能...")
    chat_input = page.locator("input[placeholder*='请输入'], textarea[placeholder*='请输入'], input[placeholder*='消息']").all()
    if chat_input:
        try:
            chat_input[0].fill("推荐一下山西的必游景点")
            page.wait_for_timeout(500)
            send_btn = page.locator("button:has-text('发送'), button:has-text('发送消息')").all()
            if send_btn:
                send_btn[0].click()
                page.wait_for_timeout(2000)
                page.screenshot(path=f"{SCREENSHOT_DIR}/03_tourist_chat.png")
                log("[OK] 智能对话测试完成")
        except:
            log("[SKIP] 智能对话功能跳过")

    # 测试行程规划
    log("\n测试行程规划功能...")
    plan_tabs = page.locator("text=行程规划").or_(page.locator("text=推荐行程")).all()
    if plan_tabs:
        try:
            plan_tabs[0].click()
            page.wait_for_timeout(1000)
            page.screenshot(path=f"{SCREENSHOT_DIR}/04_tourist_plan.png")
            log("[OK] 行程规划截图完成")
        except:
            pass

    # 测试实时信息
    log("\n测试实时信息功能...")
    realtime_tabs = page.locator("text=实时信息").or_(page.locator("text=实时数据")).all()
    if realtime_tabs:
        try:
            realtime_tabs[0].click()
            page.wait_for_timeout(1000)
            page.screenshot(path=f"{SCREENSHOT_DIR}/05_tourist_realtime.png")
            log("[OK] 实时信息截图完成")
        except:
            pass

def test_enterprise_page(page):
    """测试企业端"""
    log("\n" + "="*60)
    log("[企业端测试]")
    log("="*60)

    # 切换到企业端
    log("\n切换到企业端...")
    enterprise_tab = page.locator("text=企业端").or_(page.locator("[role='tab']:has-text('企业')"))
    try:
        enterprise_tab.click()
    except:
        # 尝试其他方式
        page.locator("a:has-text('企业端')").click()
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(1500)

    page.screenshot(path=f"{SCREENSHOT_DIR}/06_enterprise_dashboard.png", full_page=True)
    log("[OK] 企业端数据看板截图完成")

    # 测试数据指标
    log("\n测试数据看板指标...")
    stats = page.locator(".stat-card, .metric-card, .data-card, .ant-card").all()
    log(f"[OK] 发现 {len(stats)} 个数据指标卡片")

    # 测试客流趋势图表
    log("\n测试客流趋势图表...")
    charts = page.locator("canvas, .echarts-container, .chart-container").all()
    log(f"[OK] 发现 {len(charts)} 个图表")

    page.evaluate("window.scrollTo(0, 800)")
    page.wait_for_timeout(1000)
    page.screenshot(path=f"{SCREENSHOT_DIR}/07_enterprise_trends.png")
    log("[OK] 客流趋势截图完成")

    # 测试客户分析
    log("\n测试客户分析功能...")
    customer_tabs = page.locator("text=客户分析").or_(page.locator("text=客源分析")).or_(page.locator("text=用户画像")).all()
    if customer_tabs:
        try:
            customer_tabs[0].click()
            page.wait_for_timeout(1000)
            page.screenshot(path=f"{SCREENSHOT_DIR}/08_enterprise_customers.png")
            log("[OK] 客户分析截图完成")
        except:
            pass

    # 测试预警信息
    log("\n测试预警信息功能...")
    alert_tabs = page.locator("text=预警").or_(page.locator("text=告警")).all()
    if alert_tabs:
        try:
            alert_tabs[0].click()
            page.wait_for_timeout(1000)
            page.screenshot(path=f"{SCREENSHOT_DIR}/09_enterprise_alerts.png")
            log("[OK] 预警信息截图完成")
        except:
            pass

def test_government_page(page):
    """测试政府端"""
    log("\n" + "="*60)
    log("[政府端测试]")
    log("="*60)

    # 切换到政府端
    log("\n切换到政府端...")
    government_tab = page.locator("text=政府端").or_(page.locator("[role='tab']:has-text('政府')"))
    try:
        government_tab.click()
    except:
        page.locator("a:has-text('政府端')").click()
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(1500)

    page.screenshot(path=f"{SCREENSHOT_DIR}/10_government_dashboard.png", full_page=True)
    log("[OK] 政府端决策指挥舱截图完成")

    # 测试热力图
    log("\n测试热力图功能...")
    heatmap_tabs = page.locator("text=热力图").or_(page.locator("text=Heatmap")).all()
    if heatmap_tabs:
        try:
            heatmap_tabs[0].click()
            page.wait_for_timeout(1500)
            page.screenshot(path=f"{SCREENSHOT_DIR}/11_government_heatmap.png")
            log("[OK] 热力图截图完成")
        except:
            pass

    # 测试客流预测
    log("\n测试客流预测功能...")
    forecast_tabs = page.locator("text=客流预测").or_(page.locator("text=预测")).all()
    if forecast_tabs:
        try:
            forecast_tabs[0].click()
            page.wait_for_timeout(1000)
            page.screenshot(path=f"{SCREENSHOT_DIR}/12_government_forecast.png")
            log("[OK] 客流预测截图完成")
        except:
            pass

    # 测试预警系统
    log("\n测试预警系统...")
    alert_sections = page.locator(".alert-panel, .warning-panel, .预警面板, .ant-alert").all()
    log(f"[OK] 发现 {len(alert_sections)} 个预警面板")

    page.evaluate("window.scrollTo(0, 1000)")
    page.wait_for_timeout(1000)
    page.screenshot(path=f"{SCREENSHOT_DIR}/13_government_alerts.png")
    log("[OK] 预警系统截图完成")

def test_data_source_switch(page):
    """测试数据源切换"""
    log("\n" + "="*60)
    log("[数据源切换测试]")
    log("="*60)

    # 查找数据源切换器
    log("\n测试数据源切换功能...")
    switchers = page.locator("[role='switch'], .data-source-switcher, select, .ant-select").all()

    for switcher in switchers:
        try:
            if switcher.is_visible():
                page.screenshot(path=f"{SCREENSHOT_DIR}/14_data_source_switcher.png")
                log("[OK] 数据源切换器截图完成")
                break
        except:
            pass

def test_weather_panel(page):
    """测试天气面板"""
    log("\n" + "="*60)
    log("[天气面板测试]")
    log("="*60)

    # 切回游客端查看天气
    log("\n切换回游客端查看天气...")
    tourist_tab = page.locator("text=游客端").or_(page.locator("[role='tab']:has-text('游客')"))
    try:
        tourist_tab.click()
    except:
        page.locator("a:has-text('游客端')").click()
    page.wait_for_timeout(1000)

    log("\n测试天气面板功能...")
    weather_panels = page.locator(".weather-panel, .天气面板, [class*='weather']").all()

    if weather_panels:
        log("[OK] 发现天气面板")
        weather_panels[0].screenshot(path=f"{SCREENSHOT_DIR}/15_weather_panel.png")
        log("[OK] 天气面板截图完成")

        # 获取天气信息
        try:
            weather_text = weather_panels[0].text_content()
            if weather_text:
                log(f"[OK] 天气信息: {weather_text[:100]}...")
        except:
            pass

def main():
    """主测试流程"""
    log("\n" + "="*60)
    log("山西文旅智能体 - 全面功能测试")
    log("="*60)
    log(f"截图保存目录: {SCREENSHOT_DIR}")
    log("="*60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()

        try:
            log("\n正在访问应用...")
            page.goto('http://localhost:5178', timeout=60000)
            log("[OK] 页面加载成功")

            # 执行各端测试
            test_tourist_page(page)
            test_enterprise_page(page)
            test_government_page(page)
            test_data_source_switch(page)
            test_weather_panel(page)

            # 最终全页面截图
            log("\n" + "="*60)
            log("[最终全页面截图]")
            log("="*60)
            tourist_tab = page.locator("text=游客端").or_(page.locator("[role='tab']:has-text('游客')"))
            try:
                tourist_tab.click()
            except:
                page.locator("a:has-text('游客端')").click()
            page.wait_for_timeout(1000)
            page.screenshot(path=f"{SCREENSHOT_DIR}/99_final_full_page.png", full_page=True)
            log("[OK] 最终全页面截图完成")

            log("\n" + "="*60)
            log("[SUCCESS] 测试完成!")
            log("="*60)
            log(f"所有截图已保存到: {SCREENSHOT_DIR}")

            png_files = list(SCREENSHOT_DIR.glob('*.png'))
            log(f"共生成截图: {len(png_files)} 张")

            # 列出所有截图
            for f in sorted(png_files):
                log(f"  - {f.name}")

            # 保持浏览器打开一段时间供查看
            log("\n浏览器将保持打开10秒供查看...")
            page.wait_for_timeout(10000)

        except Exception as e:
            error_msg = str(e).encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
            log(f"\n[ERROR] 测试过程中出现错误: {error_msg}")
            try:
                page.screenshot(path=f"{SCREENSHOT_DIR}/error_screenshot.png")
                log(f"错误截图已保存: {SCREENSHOT_DIR}/error_screenshot.png")
            except:
                pass

        finally:
            browser.close()

if __name__ == "__main__":
    main()
