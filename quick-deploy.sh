#!/bin/bash

# 一键部署脚本 - 在本地执行
# 使用方法: ./quick-deploy.sh

SERVER_IP="81.71.44.180"
SERVER_USER="root"
DEPLOY_DIR="/data/patent-search-frontend"
LOCAL_DIR="."

echo "=== 专利搜索前端一键部署脚本 ==="
echo "服务器: $SERVER_IP"
echo "部署目录: $DEPLOY_DIR"
echo ""

# 检查本地文件
if [ ! -f "package.json" ]; then
    echo "错误: 请在项目根目录执行此脚本"
    exit 1
fi

echo "1. 上传项目文件到服务器..."
scp -r $LOCAL_DIR $SERVER_USER@$SERVER_IP:$DEPLOY_DIR/

echo "2. 连接服务器并执行部署..."
ssh $SERVER_USER@$SERVER_IP << 'ENDSSH'
cd /data/patent-search-frontend

echo "检查Node.js..."
if ! command -v node &> /dev/null; then
    echo "安装Node.js..."
    curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
    apt-get install -y nodejs
fi

echo "安装项目依赖..."
npm install

echo "停止可能存在的服务..."
systemctl stop patent-search-frontend 2>/dev/null || true
pkill -f "vite.*5056" 2>/dev/null || true

echo "创建systemd服务..."
cat > /etc/systemd/system/patent-search-frontend.service << 'EOF'
[Unit]
Description=Patent Search Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/data/patent-search-frontend
ExecStart=/usr/bin/npm run dev
Restart=always
RestartSec=10
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
EOF

echo "启动服务..."
systemctl daemon-reload
systemctl enable patent-search-frontend
systemctl start patent-search-frontend

echo "等待服务启动..."
sleep 5

echo "检查服务状态..."
systemctl status patent-search-frontend --no-pager

echo "检查端口监听..."
netstat -tlnp | grep 5056 || echo "端口5056未监听，请检查日志"

echo ""
echo "=== 部署完成 ==="
echo "访问地址: http://81.71.44.180:5056"
echo "查看日志: journalctl -u patent-search-frontend -f"
echo "服务管理:"
echo "  启动: systemctl start patent-search-frontend"
echo "  停止: systemctl stop patent-search-frontend"
echo "  重启: systemctl restart patent-search-frontend"
ENDSSH

echo ""
echo "=== 本地部署脚本执行完成 ==="
echo "请访问: http://81.71.44.180:5056"