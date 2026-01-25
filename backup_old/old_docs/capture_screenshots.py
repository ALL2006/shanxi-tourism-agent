from playwright.sync_api import sync_playwright
import time

# Screenshots configuration - using menu keys
screenshots = [
    {"key": "tourist", "name": "01-tourist-dashboard", "title": "游客端"},
    {"key": "enterprise", "name": "02-enterprise-dashboard", "title": "企业端"},
    {"key": "government", "name": "03-government-dashboard", "title": "政府端"},
]

base_dir = r"E:\工作区\shanxi-tourism-agent\screenshots"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})

    for screenshot_config in screenshots:
        key = screenshot_config["key"]
        name = screenshot_config["name"]
        title = screenshot_config["title"]

        print(f"\nNavigating to {key} page...")

        # Navigate to the app
        page.goto('http://localhost:5179/')
        page.wait_for_load_state('networkidle')
        time.sleep(1)

        # Click on the menu item using data-key attribute
        page.click(f'li[data-menu-id*="{key}"], li:has-text("{title}")')
        page.wait_for_load_state('networkidle')
        time.sleep(2)  # Wait for animations

        # Take full page screenshot
        screenshot_path = f"{base_dir}/{name}.png"
        page.screenshot(path=screenshot_path, full_page=True)
        print(f"Saved: {screenshot_path}")

        # Scroll and take section screenshots
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(0.5)
        page.screenshot(path=f"{base_dir}/{name}-top.png")

        # Scroll to middle
        page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
        time.sleep(0.5)
        page.screenshot(path=f"{base_dir}/{name}-middle.png")

        # Scroll to bottom
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(0.5)
        page.screenshot(path=f"{base_dir}/{name}-bottom.png")

    browser.close()
    print("\n✅ All screenshots completed!")
