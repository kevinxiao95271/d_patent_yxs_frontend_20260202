import paramiko
import os
import sys

# 服务器信息
HOSTNAME = '81.71.44.180'
PORT = 22
USERNAME = 'root'
PASSWORD = 'Yiguo9527_'
REMOTE_DIR = '/data/patent-search-frontend'
LOCAL_DIR = os.getcwd()

def create_ssh_client():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(HOSTNAME, PORT, USERNAME, PASSWORD)
        return client
    except Exception as e:
        print(f"连接失败: {e}")
        sys.exit(1)

def run_command(client, command):
    print(f"执行命令: {command}")
    stdin, stdout, stderr = client.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    
    if out:
        print(out)
    if err:
        print(f"错误输出: {err}")
    
    return exit_status

def upload_files(client):
    print("开始上传文件...")
    sftp = client.open_sftp()
    
    # 确保远程目录存在
    try:
        sftp.stat(REMOTE_DIR)
    except FileNotFoundError:
        print(f"创建远程目录: {REMOTE_DIR}")
        run_command(client, f"mkdir -p {REMOTE_DIR}")
    
    # 上传文件列表
    files_to_upload = [
        'package.json', 'package-lock.json', 'vite.config.js', 'index.html',
        'deploy.sh', 'src', 'public'
    ]
    
    for item in files_to_upload:
        local_path = os.path.join(LOCAL_DIR, item)
        remote_path = f"{REMOTE_DIR}/{item}"
        
        if os.path.isfile(local_path):
            print(f"上传文件: {item}")
            sftp.put(local_path, remote_path)
        elif os.path.isdir(local_path):
            print(f"上传目录: {item}")
            upload_dir(sftp, local_path, remote_path)
            
    sftp.close()
    print("文件上传完成")

def upload_dir(sftp, local_dir, remote_dir):
    # 确保远程子目录存在
    try:
        sftp.stat(remote_dir)
    except FileNotFoundError:
        sftp.mkdir(remote_dir)
    
    for item in os.listdir(local_dir):
        if item.startswith('.') or item == 'node_modules':
            continue
            
        local_path = os.path.join(local_dir, item)
        remote_path = f"{remote_dir}/{item}"
        
        if os.path.isfile(local_path):
            sftp.put(local_path, remote_path)
        elif os.path.isdir(local_path):
            upload_dir(sftp, local_path, remote_path)

def main():
    print(f"连接到服务器 {HOSTNAME}...")
    client = create_ssh_client()
    
    try:
        # 1. 上传文件
        upload_files(client)
        
        # 2. 执行部署脚本
        print("\n执行部署脚本...")
        deploy_cmd = f"cd {REMOTE_DIR} && chmod +x deploy.sh && ./deploy.sh"
        run_command(client, deploy_cmd)
        
        # 3. 验证服务
        print("\n验证服务状态...")
        verify_cmd = "systemctl status patent-search-frontend --no-pager && netstat -tlnp | grep 5056"
        run_command(client, verify_cmd)
        
    finally:
        client.close()
        print("\n连接已关闭")

if __name__ == '__main__':
    main()
