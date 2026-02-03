#!/bin/bash

# 专利搜索前端部署脚本
# 使用方法: ./deploy.sh

echo "开始部署专利搜索前端应用..."

# 设置变量
APP_NAME="patent-search-frontend"
DEPLOY_DIR="/data/$APP_NAME"
PORT=5056

# 创建部署目录
echo "创建部署目录: $DEPLOY_DIR"
sudo mkdir -p $DEPLOY_DIR
cd $DEPLOY_DIR

# 检查Node.js是否安装
if ! command -v node &> /dev/null || [[ "$(node -v)" != v16* ]]; then
    echo "Node.js 未安装或版本不匹配，正在安装 Node.js 16.x..."
    # 卸载旧版本
    sudo yum remove -y nodejs npm
    # 清理旧的源配置
    sudo rm -f /etc/yum.repos.d/nodesource-*.repo
    # 安装 Node.js 16.x (兼容 CentOS 7)
    curl -fsSL https://rpm.nodesource.com/setup_16.x | sudo -E bash -
    sudo yum install -y nodejs
fi

# 检查npm是否可用
if ! command -v npm &> /dev/null; then
    echo "npm 不可用，请检查Node.js安装"
    exit 1
fi

echo "Node.js 版本: $(node --version)"
echo "npm 版本: $(npm --version)"

# 复制项目文件（假设当前目录有项目文件）
echo "复制项目文件..."
cp -r ../patent-search-frontend/* . 2>/dev/null || echo "请手动复制项目文件到 $DEPLOY_DIR"

# 安装依赖
echo "安装项目依赖..."
npm install

# 检查端口是否被占用
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null ; then
    echo "端口 $PORT 被占用，正在停止占用进程..."
    sudo kill -9 $(lsof -t -i:$PORT) 2>/dev/null || true
fi

# 创建systemd服务文件
echo "创建systemd服务..."
sudo tee /etc/systemd/system/$APP_NAME.service > /dev/null <<EOF
[Unit]
Description=Patent Search Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$DEPLOY_DIR
ExecStart=/usr/bin/npm run dev
Restart=always
RestartSec=10
Environment=NODE_ENV=production
Environment=PORT=$PORT

[Install]
WantedBy=multi-user.target
EOF

# 重新加载systemd并启动服务
echo "启动服务..."
sudo systemctl daemon-reload
sudo systemctl enable $APP_NAME
sudo systemctl start $APP_NAME

# 检查服务状态
echo "检查服务状态..."
sudo systemctl status $APP_NAME --no-pager

echo "部署完成！"
echo "应用运行在: http://81.71.44.180:$PORT"
echo "查看日志: sudo journalctl -u $APP_NAME -f"
echo "停止服务: sudo systemctl stop $APP_NAME"
echo "重启服务: sudo systemctl restart $APP_NAME"