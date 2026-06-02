<template>
  <div class="page-container">
    <el-card class="banner-card" :body-style="{ padding: '0' }">
      <div class="system-banner">
        <el-icon :size="36"><Monitor /></el-icon>
        <h1>智能校园门禁识别系统</h1>
        <p>Smart Campus Gate Recognition System</p>
      </div>
    </el-card>

    <el-alert
      type="success"
      :closable="false"
      center
      class="welcome-alert"
    >
      <template #title>
        <span style="font-size:15px">欢迎使用智能校园门禁识别系统，请选择下方的功能模块进行操作</span>
      </template>
    </el-alert>

    <el-row :gutter="20" class="function-grid">
      <el-col :xs="24" :sm="12" :md="8" v-for="card in functionCards" :key="card.name">
        <el-card
          shadow="hover"
          class="card-hover func-card"
          :body-style="{ padding: '32px 20px', textAlign: 'center' }"
          @click="navigateTo(card.route)"
        >
          <div class="func-icon" :style="{ color: card.color }">
            <el-icon :size="48"><component :is="card.icon" /></el-icon>
          </div>
          <h3 class="func-title">{{ card.title }}</h3>
          <p class="func-desc">{{ card.desc }}</p>
        </el-card>
      </el-col>
    </el-row>

    <div class="footer-text">
      &copy; 2026 智能校园门禁系统 v1.0
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { Monitor, UserFilled, VideoCamera, WarningFilled, DataAnalysis, Lock } from '@element-plus/icons-vue'

const router = useRouter()

const functionCards = [
  { title: '人脸注册页面', desc: '录入新用户人脸信息', color: '#17a2b8', icon: UserFilled, route: '/enroll' },
  { title: '实时识别页面', desc: '监控实时通行画面', color: '#409eff', icon: VideoCamera, route: '/recognition' },
  { title: '异常告警页面', desc: '查看异常通行记录', color: '#f56c6c', icon: WarningFilled, route: '/alarm' },
  { title: '统计报表页面', desc: '通行数据分析图表', color: '#67c23a', icon: DataAnalysis, route: '/report' },
  { title: '权限管理页面', desc: '用户权限与配置', color: '#e6a23c', icon: Lock, route: '/permission' }
]

const navigateTo = (route) => {
  router.push(route)
}
</script>

<style scoped>
.system-banner {
  background: linear-gradient(135deg, #ffd700 0%, #ffb800 100%);
  padding: 36px 20px;
  text-align: center;
  border-radius: 8px 8px 0 0;
}

.system-banner h1 {
  margin: 12px 0 6px;
  font-size: 28px;
  color: #1a1a2e;
  font-weight: 700;
}

.system-banner p {
  color: #555;
  font-size: 13px;
  letter-spacing: 1px;
}

.welcome-alert {
  margin: 20px 0;
}

.function-grid {
  margin-bottom: 20px;
}

.func-card {
  margin-bottom: 20px;
  border-top: 4px solid transparent;
}

.func-card:nth-child(1) { border-top-color: #17a2b8; }
.func-card:nth-child(2) { border-top-color: #409eff; }
.func-card:nth-child(3) { border-top-color: #f56c6c; }
.func-card:nth-child(4) { border-top-color: #67c23a; }
.func-card:nth-child(5) { border-top-color: #e6a23c; }

.func-icon {
  margin-bottom: 14px;
}

.func-title {
  font-size: 17px;
  color: #303133;
  font-weight: 600;
  margin: 0 0 8px;
}

.func-desc {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.footer-text {
  text-align: center;
  color: #c0c4cc;
  font-size: 13px;
  padding: 10px 0 20px;
}
</style>
