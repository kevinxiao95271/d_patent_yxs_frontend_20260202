import paramiko
import sys
import os
import time

# 服务器信息
HOSTNAME = '81.71.44.180'
PORT = 22
USERNAME = 'root'
PASSWORD = 'Yiguo9527_'
REMOTE_DIR = '/data/patent-search-frontend'
LOCAL_DIST_DIR = os.path.join(os.getcwd(), 'dist')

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

def upload_dist(client):
    print("\n--- 上传 dist 目录 ---")
    sftp = client.open_sftp()
    
    remote_dist_dir = f"{REMOTE_DIR}/dist"
    
    # 确保远程目录存在
    run_command(client, f"mkdir -p {remote_dist_dir}")
    
    # 遍历本地 dist 目录上传
    for root, dirs, files in os.walk(LOCAL_DIST_DIR):
        relative_path = os.path.relpath(root, LOCAL_DIST_DIR)
        if relative_path == '.':
            remote_root = remote_dist_dir
        else:
            remote_root = f"{remote_dist_dir}/{relative_path.replace(os.sep, '/')}"
            try:
                sftp.mkdir(remote_root)
            except IOError:
                pass # 目录可能已存在
        
        for file in files:
            local_file = os.path.join(root, file)
            remote_file = f"{remote_root}/{file}"
            print(f"上传: {file}")
            sftp.put(local_file, remote_file)
            
    sftp.close()

def main():
    client = create_ssh_client()
    try:
        # 1. 停止之前的 node 服务（如果有）
        run_command(client, "systemctl stop patent-search-frontend", ignore_error=True)
        run_command(client, "systemctl disable patent-search-frontend", ignore_error=True)
        
        # 2. 安装 Nginx
        print("\n--- 安装 Nginx ---")
        run_command(client, "yum install -y epel-release", ignore_error=True)
        run_command(client, "yum install -y nginx", ignore_error=True)
        
        # 3. 上传静态文件
        upload_dist(client)
        
        # 4. 配置 Nginx
        print("\n--- 配置 Nginx ---")
        nginx_conf = """server {
    listen 5056;
    server_name _;

    root /data/patent-search-frontend/dist;
    index index.html;

    # 开启 gzip
    gzip on;
    gzip_min_length 1k;
    gzip_comp_level 6;
    gzip_types text/plain application/javascript application/x-javascript text/css application/xml text/javascript application/x-httpd-php image/jpeg image/gif image/png;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://localhost:5053/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
"""
        # 写入配置文件
        cmd = f"printf '{nginx_conf}' > /etc/nginx/conf.d/patent-search.conf"
        run_command(client, cmd)
        
        # 确保主配置文件包含 conf.d (CentOS 默认包含，但检查一下是个好习惯，不过这里直接假设默认配置)
        
        # 5. 启动/重载 Nginx
        print("\n--- 启动 Nginx ---")
        run_command(client, "systemctl enable nginx")
        run_command(client, "systemctl restart nginx")
        
        # 6. 验证
        print("\n--- 验证服务 ---")
        time.sleep(2)
        run_command(client, "systemctl status nginx --no-pager")
        run_command(client, "netstat -tlnp | grep 5056")
        
    finally:
        client.close()

if __name__ == '__main__':
    main()
