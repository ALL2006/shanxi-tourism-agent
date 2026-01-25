"""
前后端端口配置
提供多组端口组合作为兜底策略
"""

# 端口配置组 - 按优先级排序
PORT_CONFIGS = [
    {"backend": 8000, "frontend": 5173, "name": "默认端口"},
    {"backend": 8001, "frontend": 5174, "name": "备用端口1"},
    {"backend": 8002, "frontend": 5175, "name": "备用端口2"},
    {"backend": 8003, "frontend": 5176, "name": "备用端口3"},
    {"backend": 8004, "frontend": 5177, "name": "备用端口4"},
]

def get_available_port_config():
    """
    获取可用的端口配置
    检查每组端口是否被占用，返回第一组可用的配置
    """
    import socket

    for config in PORT_CONFIGS:
        backend_port = config["backend"]
        frontend_port = config["frontend"]

        # 检查端口是否可用
        if is_port_available(backend_port) and is_port_available(frontend_port):
            print(f"✅ 使用端口配置: {config['name']} (后端:{backend_port}, 前端:{frontend_port})")
            return config
        else:
            status_backend = "占用" if not is_port_available(backend_port) else "可用"
            status_frontend = "占用" if not is_port_available(frontend_port) else "可用"
            print(f"⏭️  跳过 {config['name']}: 后端{backend_port}({status_backend}), 前端{frontend_port}({status_frontend})")

    # 如果所有端口都被占用，动态生成端口配置
    print("⚠️  所有预定义端口都被占用，使用动态端口")
    return {
        "backend": 8000,
        "frontend": 5173,
        "name": "动态端口"
    }

def is_port_available(port):
    """检查端口是否可用"""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('127.0.0.1', port))
            return True
    except OSError:
        return False

def get_current_port_config():
    """
    获取当前运行的端口配置
    通过检测实际运行的进程来确定端口
    """
    import subprocess
    import re

    # 查找后端端口
    backend_port = None
    try:
        result = subprocess.run(
            ['netstat', '-ano'],
            capture_output=True,
            text=True
        )
        for line in result.stdout.split('\n'):
            if 'LISTENING' in line and ':800' in line:
                match = re.search(r':(800\d)\s', line)
                if match:
                    backend_port = int(match.group(1))
                    break
    except:
        pass

    # 查找前端端口
    frontend_port = None
    try:
        result = subprocess.run(
            ['netstat', '-ano'],
            capture_output=True,
            text=True
        )
        for line in result.stdout.split('\n'):
            if 'LISTENING' in line and (':517' in line or ':518' in line):
                match = re.search(r':(51[789]\d)\s', line)
                if match:
                    frontend_port = int(match.group(1))
                    break
    except:
        pass

    # 查找匹配的配置
    if backend_port and frontend_port:
        for config in PORT_CONFIGS:
            if config["backend"] == backend_port and config["frontend"] == frontend_port:
                return config

    # 返回检测到的端口（即使不匹配预定义配置）
    return {
        "backend": backend_port or 8000,
        "frontend": frontend_port or 5173,
        "name": "当前运行端口"
    }

if __name__ == "__main__":
    # 测试端口可用性
    print("=== 检测端口可用性 ===")
    config = get_available_port_config()
    print(f"\n建议的配置:")
    print(f"  后端端口: {config['backend']}")
    print(f"  前端端口: {config['frontend']}")
    print(f"  配置名称: {config['name']}")

    print("\n=== 检测当前运行端口 ===")
    current = get_current_port_config()
    print(f"\n当前运行:")
    print(f"  后端端口: {current['backend']}")
    print(f"  前端端口: {current['frontend']}")
    print(f"  配置名称: {current['name']}")

    if current['backend'] != config['backend'] or current['frontend'] != config['frontend']:
        print(f"\n⚠️  当前端口与建议配置不匹配！")
        print(f"   建议: 重启服务使用端口 {config['backend']} (后端) + {config['frontend']} (前端)")
