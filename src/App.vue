<template>
  <div class="container">
    <h1>专利搜索系统</h1>
    
    <div class="search-form">
      <div class="input-group">
        <label for="searchInput">搜索关键词：</label>
        <textarea 
          id="searchInput"
          class="search-textarea"
          v-model="searchQuery" 
          placeholder="请输入搜索关键词..."
          @keyup.ctrl.enter="handleSearch"
          :disabled="loading"
        ></textarea>
        <div class="hint">按 Ctrl + Enter 进行搜索</div>
      </div>
      
      <button 
        class="search-btn" 
        @click="handleSearch"
        :disabled="loading || !searchQuery.trim()"
      >
        {{ loading ? '搜索中...' : '搜索' }}
      </button>
    </div>

    <div class="result-section">
      <label>搜索结果：</label>
      <div 
        class="result-box"
        :class="{
          'loading': loading,
          'error': error,
          'success': result && !error
        }"
      >
        <div v-if="loading">
          正在搜索，请稍候...
        </div>
        <div v-else-if="error">
          {{ error }}
          <div v-if="debugMode" class="debug-info">
            <button @click="toggleDebug" class="debug-btn">隐藏调试信息</button>
            <pre>{{ debugData }}</pre>
          </div>
          <div v-else>
            <button @click="toggleDebug" class="debug-btn">显示调试信息</button>
          </div>
        </div>
        <div v-else-if="result">
          {{ result }}
        </div>
        <div v-else>
          暂无搜索结果
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'App',
  data() {
    return {
      searchQuery: '',
      result: '',
      loading: false,
      error: null,
      debugMode: false,
      debugData: ''
    }
  },
  methods: {
    async handleSearch() {
      if (!this.searchQuery.trim()) {
        return
      }

      this.loading = true
      this.error = null
      this.result = ''

      try {
        console.log('发送搜索请求:', this.searchQuery.trim())
        
        // 设置20秒超时，使用正确的API格式
        const response = await axios.post(
          '/api/patent_sch_1',
          this.searchQuery.trim(), // 直接发送文本，不是JSON对象
          {
            timeout: 20000, // 20秒超时
            headers: {
              'accept': 'application/json;charset=UTF-8',
              'Content-Type': 'text/plain'
            }
          }
        )

        console.log('API响应:', response.data)

        // 根据实际JSON结构提取文本内容
        let extractedText = null;
        
        try {
          // 正确的路径：remoteResponse.outputs[0].outputs[0].results.message.data.text
          if (response.data.remoteResponse && 
              response.data.remoteResponse.outputs && 
              response.data.remoteResponse.outputs[0] && 
              response.data.remoteResponse.outputs[0].outputs && 
              response.data.remoteResponse.outputs[0].outputs[0] && 
              response.data.remoteResponse.outputs[0].outputs[0].results && 
              response.data.remoteResponse.outputs[0].outputs[0].results.message && 
              response.data.remoteResponse.outputs[0].outputs[0].results.message.data && 
              response.data.remoteResponse.outputs[0].outputs[0].results.message.data.text) {
            
            extractedText = response.data.remoteResponse.outputs[0].outputs[0].results.message.data.text;
            console.log('成功提取文本内容');
          }
          
          // 备用路径：直接从displayText获取
          else if (response.data.displayText) {
            extractedText = response.data.displayText;
            console.log('从displayText字段提取文本内容');
          }
          
        } catch (e) {
          console.error('提取文本时出错:', e);
        }

        if (extractedText) {
          this.result = extractedText;
        } else {
          this.error = '无法找到文本内容，请查看调试信息';
          this.debugData = JSON.stringify(response.data, null, 2);
          console.log('完整响应结构:', JSON.stringify(response.data, null, 2));
        }

      } catch (err) {
        console.error('搜索请求失败:', err)
        
        if (err.code === 'ECONNABORTED') {
          this.error = '请求超时（20秒），请检查网络连接或稍后重试'
        } else if (err.response) {
          this.error = `服务器错误: ${err.response.status} - ${err.response.statusText}`
          if (err.response.data) {
            console.log('错误响应数据:', err.response.data)
          }
        } else if (err.request) {
          this.error = '无法连接到服务器，请检查后端服务是否在 localhost:5053 正常运行'
        } else {
          this.error = `请求失败: ${err.message}`
        }
      } finally {
        this.loading = false
      }
    },

    toggleDebug() {
      this.debugMode = !this.debugMode
    }
  }
}
</script>