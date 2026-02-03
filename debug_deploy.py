import paramiko
import sys
import time

# 服务器信息
HOSTNAME = '81.71.44.180'
PORT = 22
USERNAME = 'root'
PASSWORD = 'Yiguo9527_'

def create_ssh_client():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(HOSTNAME, PORT, USERNAME, PASSWORD)
        return client
    except Exception as e:
        print(f"连接失败: {e}")
        sys.exit(1)

def run_command_live(client, command):
    print(f"执行命令: {command}")
    stdin, stdout, stderr = client.exec_command(command, get_pty=True)
    
    while not stdout.channel.exit_status_ready():
        if stdout.channel.recv_ready():
            data = stdout.channel.recv(1024).decode()
            print(data, end='')
            sys.stdout.flush()
        time.sleep(0.1)
    
    # 读取剩余输出
    if stdout.channel.recv_ready():
        data = stdout.channel.recv(1024).decode()
        print(data, end='')
    
    exit_status = stdout.channel.recv_exit_status()
    print(f"\n命令结束，状态码: {exit_status}")
    return exit_status

def main():
    client = create_ssh_client()
    try:
        # 检查上次执行结果
        print("--- 检查上次部署状态 ---")
        run_command_live(client, "cat /data/patent-search-frontend/deploy_log.txt 2>/dev/null || echo 'No log'")
        run_command_live(client, "node -v")
        run_command_live(client, "npm -v")
        
        # 重新执行部署，并重定向输出以便调试，同时使用 tee 显示
        print("\n--- 重新执行部署 ---")
        cmd = "cd /data/patent-search-frontend && chmod +x deploy.sh && ./deploy.sh"
        run_command_live(client, cmd)
        
        print("\n--- 验证服务 ---")
        run_command_live(client, "systemctl status patent-search-frontend --no-pager")
        run_command_live(client, "netstat -tlnp | grep 5056")
        
    finally:
        client.close()

if __name__ == '__main__':
    main()
