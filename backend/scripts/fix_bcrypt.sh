#!/bin/bash
# ===========================================
# 修复 bcrypt 兼容性问题
# 将 bcrypt 从 4.2.0 降级到 4.1.3
# ===========================================

set -e

echo "=================================================="
echo "🔧 修复 bcrypt 兼容性问题"
echo "=================================================="
echo ""

# 检查是否在容器内
if [ ! -f /.dockerenv ] && [ ! -f /run/.containerenv ]; then
    echo "⚠️  警告: 似乎不在 Docker 容器内"
    echo "   如果在宿主机上运行，请确认这是您想要的操作"
    echo ""
    read -p "继续? (y/N) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "操作已取消"
        exit 1
    fi
fi

echo "📋 当前 bcrypt 版本:"
python -c "import bcrypt; print(f'  bcrypt: {bcrypt.__version__}')" 2>/dev/null || echo "  无法获取版本信息"

echo ""
echo "📦 正在降级 bcrypt 到 4.1.3..."
pip install --no-cache-dir bcrypt==4.1.3

echo ""
echo "✅ 验证安装:"
python -c "import bcrypt; print(f'  新版本: {bcrypt.__version__}')"

echo ""
echo "🧪 测试密码加密功能:"
python << 'EOF'
from passlib.context import CryptContext
import sys

try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    # 测试加密
    test_password = "TestPassword123"
    hashed = pwd_context.hash(test_password)
    
    # 测试验证
    is_valid = pwd_context.verify(test_password, hashed)
    
    if is_valid:
        print("  ✅ 密码加密和验证功能正常")
        sys.exit(0)
    else:
        print("  ❌ 密码验证失败")
        sys.exit(1)
except Exception as e:
    print(f"  ❌ 测试失败: {e}")
    sys.exit(1)
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "=================================================="
    echo "✅ 修复完成！"
    echo "=================================================="
    echo ""
    echo "📝 后续步骤:"
    echo "  1. 如果在容器内运行，请退出容器: exit"
    echo "  2. 重启后端服务:"
    echo "     docker-compose -f docker-compose.prod.yml restart backend"
    echo "  3. 检查日志确认没有错误:"
    echo "     docker logs frp-backend --tail=50 | grep bcrypt"
    echo ""
    echo "  应该看到: ✅ bcrypt密码加密初始化成功"
    echo "  不应看到: (trapped) error reading bcrypt version"
    echo ""
else
    echo ""
    echo "❌ 修复失败，请检查错误信息"
    exit 1
fi

