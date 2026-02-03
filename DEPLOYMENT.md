# 服务器部署说明

## 服务器信息
- 服务器IP: 81.71.44.180
- 部署目录: /data/patent-search-frontend
- 运行端口: 5056

## 部署步骤

### 1. 连接服务器
```bash
ssh root@81.71.44.180
```

### 2. 创建部署目录
```bash
mkdir -p /data/patent-search-frontend
cd /data
```

### 3. 上传项目文件
将本地项目文件上传到服务器的 `/data/patent-search-frontend` 目录

可以使用以下方法之一：
- scp命令上传
- git clone（如果代码已推送到仓库）
- 使用FTP工具

#### 使用scp上传（在本地执行）：
```bash
scp -r . root@81.71.44.180:/data/patent-search-frontend/
```

#### 或使用git clone（在服务器执行）：
```bash
cd /data
git clone <your-repository-url> patent-search-frontend
cd patent-search-frontend
git checkout pf-20260203
```

### 4. 执行部署脚本
```bash
cd /data/patent-search-frontend
chmod +x deploy.sh
./deploy.sh
```

### 5. 检查服务状态
```bash
# 查看服务状态
sudo systemctl status patent-search-frontend

# 查看实时日志
sudo journalctl -u patent-search-frontend -f

# 检查端口是否监听
netstat -tlnp | grep 5056
```

## 服务管理命令

```bash
# 启动服务
sudo systemctl start patent-search-frontend

# 停止服务
sudo systemctl stop patent-search-frontend

# 重启服务
sudo systemctl restart patent-search-frontend

# 查看服务状态
sudo systemctl status patent-search-frontend

# 查看日志
sudo journalctl -u patent-search-frontend -f
```

## 访问应用

部署成功后，可以通过以下地址访问：
- http://81.71.44.180:5056

## 防火墙设置

如果无法访问，可能需要开放端口：
```bash
# Ubuntu/Debian
sudo ufw allow 5056

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=5056/tcp
sudo firewall-cmd --reload
```

## 故障排除

1. **端口被占用**：
   ```bash
   sudo lsof -i :5056
   sudo kill -9 <PID>
   ```

2. **Node.js未安装**：
   ```bash
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   sudo apt-get install -y nodejs
   ```

3. **权限问题**：
   ```bash
   sudo chown -R root:root /data/patent-search-frontend
   sudo chmod -R 755 /data/patent-search-frontend
   ```

4. **查看详细错误日志**：
   ```bash
   sudo journalctl -u patent-search-frontend --no-pager
   ```

## 注意事项

1. 确保后端服务（端口5053）在同一服务器上运行
2. 应用配置为允许外部访问（host: '0.0.0.0'）
3. 服务会自动重启，如果进程意外退出
4. 日志会记录在systemd journal中