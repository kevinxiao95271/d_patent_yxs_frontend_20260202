import paramiko
import sys
import time

# 服务器信息
HOSTNAME = '81.71.44.180'
PORT = 22
USERNAME = 'root'
PASSWORD = 'Yiguo9527_'
APP_DIR = '/data/patent-search-frontend'
NODE_VERSION = 'v14.21.3'
NODE_DIST = f'node-{NODE_VERSION}-linux-x64'
NODE_URL = f'https://npmmirror.com/mirrors/node/{NODE_VERSION}/{NODE_DIST}.tar.xz'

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
        # 1. 清理旧环境
        print("\n--- 清理环境 ---")
        run_command(client, "rm -rf /usr/local/lib/nodejs", ignore_error=True)
        run_command(client, "rm -f /usr/bin/node /usr/bin/npm /usr/bin/npx", ignore_error=True)
        run_command(client, "yum remove -y nodejs npm", ignore_error=True) # 再次确保卸载
        
        # 2. 下载并安装 Node.js 二进制包
        print("\n--- 下载并安装 Node.js ---")
        run_command(client, "mkdir -p /usr/local/lib/nodejs")
        # 检查是否已下载（避免重复下载）
        check_cmd = f"ls /tmp/{NODE_DIST}.tar.xz >/dev/null 2>&1"
        if run_command(client, check_cmd, ignore_error=True) != 0:
            run_command(client, f"wget {NODE_URL} -O /tmp/{NODE_DIST}.tar.xz")
        
        run_command(client, f"tar -xJvf /tmp/{NODE_DIST}.tar.xz -C /usr/local/lib/nodejs")
        
        # 3. 建立软链接
        print("\n--- 配置软链接 ---")
        node_path = f"/usr/local/lib/nodejs/{NODE_DIST}/bin"
        run_command(client, f"ln -sf {node_path}/node /usr/bin/node")
        run_command(client, f"ln -sf {node_path}/npm /usr/bin/npm")
        run_command(client, f"ln -sf {node_path}/npx /usr/bin/npx")
        
        # 4. 验证版本
        print("\n--- 验证版本 ---")
        run_command(client, "node -v")
        run_command(client, "npm -v")
        
        # 5. 部署应用
        print("\n--- 部署应用 ---")
        run_command(client, f"mkdir -p {APP_DIR}")
        
        # 停止旧服务
        run_command(client, "systemctl stop patent-search-frontend", ignore_error=True)
        
        # 重新创建 service 文件（确保 ExecStart 指向正确的路径）
        # 注意：这里我们用了 /usr/bin/npm，它是软链接，应该没问题。
        # 但为了保险，我们可以直接用绝对路径，或者保留 /usr/bin/npm
        
        # 安装依赖
        print("\n--- 安装依赖 ---")
        # 有时 npm install 会因为 cache 问题失败，先 clean 一下
        run_command(client, f"cd {APP_DIR} && npm install")
        
        # 6. 启动服务
        print("\n--- 启动服务 ---")
        # 重新生成 systemd 文件，确保路径正确
        service_file_content = f"""[Unit]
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
        # 使用 printf 写入文件
        # 需要注意转义换行符
        cmd = f"printf '{service_file_content}' > /etc/systemd/system/patent-search-frontend.service"
        run_command(client, cmd)
        
        run_command(client, "systemctl daemon-reload")
        run_command(client, "systemctl enable patent-search-frontend")
        run_command(client, "systemctl restart patent-search-frontend")
        
        # 7. 最终检查
        print("\n--- 最终检查 ---")
        time.sleep(5)
        run_command(client, "systemctl status patent-search-frontend --no-pager")
        run_command(client, "netstat -tlnp | grep 5056")
        
    finally:
        client.close()

if __name__ == '__main__':
    main()
