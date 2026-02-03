import paramiko
import sys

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

def run_command(client, command):
    print(f"\n>>> 执行: {command}")
    stdin, stdout, stderr = client.exec_command(command)
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if out: print(out)
    if err: print(f"ERROR: {err}")

def main():
    client = create_ssh_client()
    try:
        run_command(client, "cat /etc/redhat-release")
        run_command(client, "uname -m")
        run_command(client, "ldd --version")
        run_command(client, "echo $LD_LIBRARY_PATH")
    finally:
        client.close()

if __name__ == '__main__':
    main()
