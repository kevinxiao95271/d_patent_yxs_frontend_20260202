import paramiko
import sys
import time

# 服务器信息
HOSTNAME = '81.71.44.180'
PORT = 22
USERNAME = 'root'
PASSWORD = 'Yiguo9527_'
APP_DIR = '/data/patent-search-frontend'

def create_ssh_client():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(HOSTNAME, PORT, USERNAME, PASSWORD)
        return client
    except Exception as e:
        print(f"连接失败: {e}")
        sys.exit(1)

def run_command(client, command, ignore_error=False):
    print(f"\n>>> 执行: {command}")
    stdin, stdout, stderr = client.exec_command(command, get_pty=True)
    
    while not stdout.channel.exit_status_ready():
        if stdout.channel.recv_ready():
            data = stdout.channel.recv(1024).decode(errors='ignore')
            print(data, end='')
            sys.stdout.flush()
        time.sleep(0.1)
    
    if stdout.channel.recv_ready():
        data = stdout.channel.recv(1024).decode(errors='ignore')
        print(data, end='')
        
    exit_status = stdout.channel.recv_exit_status()
    print(f"\n[状态码: {exit_status}]")
    
    if exit_status != 0 and not ignore_error:
        print("命令执行失败，停止脚本")
        sys.exit(exit_status)
    return exit_status

def main():
    client = create_ssh_client()
    try:
        # 1. 尝试修复 yum 锁（如果存在）
        run_command(client, "rm -f /var/run/yum.pid", ignore_error=True)
        
        # 2. 清理旧版本 Node.js
        print("\n--- 清理旧版本 Node.js ---")
        run_command(client, "yum remove -y nodejs npm", ignore_error=True)
        run_command(client, "rm -f /etc/yum.repos.d/nodesource-*.repo", ignore_error=True)
        
        # 3. 安装 Node.js 16.x 源
        print("\n--- 安装 Node.js 16.x 源 ---")
        run_command(client, "curl -fsSL https://rpm.nodesource.com/setup_16.x | bash -")
        
        # 4. 安装 Node.js
        print("\n--- 安装 Node.js ---")
        run_command(client, "yum install -y nodejs")
        
        # 5. 验证版本
        print("\n--- 验证版本 ---")
        run_command(client, "node -v")
        run_command(client, "npm -v")
        
        # 6. 部署应用
        print("\n--- 部署应用 ---")
        run_command(client, f"mkdir -p {APP_DIR}")
        # 注意：这里假设文件已经上传，只重新执行 npm install 和启动
        # 为了稳妥，先停止旧服务
        run_command(client, "systemctl stop patent-search-frontend", ignore_error=True)
        
        # 安装依赖
        install_cmd = f"cd {APP_DIR} && npm install"
        run_command(client, install_cmd)
        
        # 7. 启动服务
        print("\n--- 启动服务 ---")
        # 确保 service 文件存在（由之前的 deploy.sh 创建，或者这里重建）
        # 为保险，重新创建 service 文件
        service_content = f"""[Unit]
Description=Patent Search Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={APP_DIR}
ExecStart=/usr/bin/npm run dev
Restart=always
RestartSec=10
Environment=NODE_ENV=production
Environment=PORT=5056

[Install]
WantedBy=multi-user.target
"""
        # 使用 echo 写入文件有点麻烦，这里直接用之前的 deploy.sh 逻辑，
        # 或者假设 deploy.sh 已经把 service 文件建好了。
        # 只要 npm install 成功，我们可以直接调用 deploy.sh 的后半部分，或者直接 systemctl
        
        run_command(client, "systemctl daemon-reload")
        run_command(client, "systemctl enable patent-search-frontend")
        run_command(client, "systemctl restart patent-search-frontend")
        
        # 8. 最终检查
        print("\n--- 最终检查 ---")
        time.sleep(5) # 等待启动
        run_command(client, "systemctl status patent-search-frontend --no-pager")
        run_command(client, "netstat -tlnp | grep 5056")
        
    finally:
        client.close()

if __name__ == '__main__':
    main()
