"""快速验证脚本：检查后端设置是否正确"""

import sys
from pathlib import Path


def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print("❌ Python 版本必须 >= 3.11")
        print(f"   当前版本: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python 版本: {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """检查关键依赖"""
    required_modules = [
        "langchain",
        "langgraph",
        "fastapi",
        "uvicorn",
        "pydantic",
        "chromadb",
        "langchain_openai",
        "langchain_community",
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - 未安装")
            missing.append(module)
    
    return len(missing) == 0


def check_env_file():
    """检查环境变量文件"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_example.exists():
        print("⚠️  .env.example 文件不存在")
        return False
    
    if not env_file.exists():
        print("⚠️  .env 文件不存在，请从 .env.example 复制并配置")
        print("   命令: copy .env.example .env  (Windows)")
        print("   命令: cp .env.example .env  (Linux/macOS)")
        return False
    
    print("✅ .env 文件存在")
    return True


def check_directories():
    """检查必要的目录"""
    required_dirs = [
        Path("src"),
        Path("src/agent"),
        Path("src/api"),
        Path("src/lib"),
        Path("src/models"),
        Path("src/services"),
        Path("src/tools"),
    ]
    
    missing = []
    for dir_path in required_dirs:
        if not dir_path.exists():
            print(f"❌ 目录不存在: {dir_path}")
            missing.append(dir_path)
        else:
            print(f"✅ 目录存在: {dir_path}")
    
    return len(missing) == 0


def main():
    """主验证函数"""
    print("=" * 50)
    print("后端设置验证")
    print("=" * 50)
    print()
    
    results = []
    
    print("1. 检查 Python 版本...")
    results.append(check_python_version())
    print()
    
    print("2. 检查依赖包...")
    results.append(check_dependencies())
    print()
    
    print("3. 检查环境变量文件...")
    results.append(check_env_file())
    print()
    
    print("4. 检查项目结构...")
    results.append(check_directories())
    print()
    
    print("=" * 50)
    if all(results):
        print("✅ 所有检查通过！可以启动后端服务。")
        print()
        print("启动命令:")
        print("  python run.py")
        print("  或")
        print("  uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload")
        print()
        print("注意：必须从 backend/ 目录运行，因为导入路径使用 src.xxx 格式")
        return 0
    else:
        print("❌ 部分检查未通过，请修复后重试。")
        return 1


if __name__ == "__main__":
    sys.exit(main())

