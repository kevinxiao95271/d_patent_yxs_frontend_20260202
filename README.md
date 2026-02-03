# 专利搜索前端应用

这是一个Vue.js前端应用，用于调用后端专利搜索API并展示结果。

## 功能特性

- 简洁的搜索界面，包含输入框和搜索按钮
- 20秒超时设置，适应后端长时间处理
- 自动解析API返回数据中的 `outputs.results.message.data.text` 字段
- 响应式设计，支持加载状态和错误处理

## 使用方法

1. 确保后端服务运行在 `http://localhost:5053`
2. 在输入框中输入搜索关键词
3. 点击"搜索"按钮或按回车键
4. 等待搜索结果显示

## 技术栈

- Vue 3
- Axios (HTTP客户端)
- Vite (构建工具)

## 开发命令

```bash
# 安装依赖
npm install

# 启动开发服务器 (端口5056)
npm run dev

# 构建生产版本
npm run build
```

## API接口

应用通过Vite代理向后端发送请求，避免CORS问题：
- 前端请求: `/api/patent-search`
- 实际转发到: `http://localhost:5053/patent-search`
- 请求体: `{ "query": "搜索关键词" }`
- 超时时间: 20秒

## 已解决的问题

1. **CORS跨域问题** - 通过Vite代理配置解决
2. **图标文件缺失** - 添加了vite.svg图标文件

## 数据解析

应用会从API响应中提取以下路径的数据并显示：
1. 主要路径：`remoteResponse.outputs[0].outputs[0].results.message.data.text`
2. 备用路径：`displayText`

如果无法找到这些路径的数据，会显示错误信息和调试选项。