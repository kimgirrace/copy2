<template>
  <div class="page-container">
    <div class="page-header">
      <h2>
        <el-icon :size="22" color="#409eff"><DataAnalysis /></el-icon>
        统计报表
      </h2>
      <div style="display:flex;gap:8px">
        <el-button :icon="RefreshRight" @click="fetchData">刷新数据</el-button>
        <el-button type="primary" :icon="Download" @click="exportReport">导出报表</el-button>
      </div>
    </div>

    <el-row :gutter="16" style="margin-bottom:20px">
      <el-col :xs="12" :sm="6" v-for="item in statCards" :key="item.title">
        <div class="stat-card" :style="{ backgroundColor: item.bgColor, color: '#fff' }">
          <div class="stat-card-body">
            <div>
              <div class="stat-card-title">{{ item.title }}</div>
              <div class="stat-card-value">{{ item.value }}</div>
            </div>
            <div class="stat-card-icon">
              <el-icon :size="32"><component :is="item.icon" /></el-icon>
            </div>
          </div>
          <div class="stat-card-footer">{{ item.desc }}</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-bottom:20px">
      <el-col :lg="8" :md="24" style="margin-bottom:20px">
        <el-card shadow="never" class="section-card">
          <template #header>异常事件类型统计</template>
          <p style="color:#909399;font-size:12px;margin:0 0 14px">以柱状图的形式直观展现异常事件的发生情况</p>
          <div style="height:250px">
            <Bar :data="barData" :options="chartOptions" />
          </div>
        </el-card>
      </el-col>

      <el-col :lg="8" :md="24" style="margin-bottom:20px">
        <el-card shadow="never" class="section-card">
          <template #header>考勤统计（今日）</template>
          <p style="color:#909399;font-size:12px;margin:0 0 14px">以统计表的形式直观展现今日的考勤状况</p>
          <el-table :data="attendanceData" size="small" style="width:100%">
            <el-table-column prop="status" label="状态" />
            <el-table-column prop="count" label="人数" width="70" />
            <el-table-column label="占比" width="150">
              <template #default="{ row }">
                <div style="display:flex;align-items:center;gap:8px">
                  <el-progress :percentage="row.percent" :stroke-width="8" style="flex:1" />
                  <span style="font-size:12px;color:#909399">{{ row.percent }}%</span>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :lg="8" :md="24" style="margin-bottom:20px">
        <el-card shadow="never" class="section-card">
          <template #header>各院系通行占比</template>
          <p style="color:#909399;font-size:12px;margin:0 0 14px;text-align:center">以环形统计图的形式直观显示各院系通行占比</p>
          <div style="height:250px">
            <Doughnut :data="doughnutData" :options="chartOptions" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span style="color:#f56c6c">
          <el-icon><WarningFilled /></el-icon> 最新异常通行告警
        </span>
      </template>
      <el-table :data="alerts" stripe size="small" style="width:100%">
        <el-table-column prop="time" label="时间" width="160" />
        <el-table-column prop="name" label="人员姓名" width="90" />
        <el-table-column prop="id" label="学号/工号" width="110" />
        <el-table-column prop="location" label="通行地点" width="120" />
        <el-table-column label="异常类型" width="120">
          <template #default="{ row }">
            <el-tag type="danger" size="small" effect="light">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="处理状态" width="90" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { DataAnalysis, RefreshRight, Download, WarningFilled, UserFilled, Clock, Monitor } from '@element-plus/icons-vue'
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement } from 'chart.js'
import { Bar, Doughnut } from 'vue-chartjs'
import { ElMessage } from 'element-plus'
import { getReportStats, getAttendanceData, getReportAlerts, getAlarmList } from '@/api'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement)

const statCards = ref([
  { title: '今日通行总人次', value: '0', bgColor: '#409eff', icon: UserFilled, desc: '直观显示今日的通行总人次' },
  { title: '异常通行总数', value: '0', bgColor: '#f56c6c', icon: WarningFilled, desc: '直观显示异常通行的总数' },
  { title: '陌生人出现次数', value: '0', bgColor: '#e6a23c', icon: Clock, desc: '直观显示陌生人出现次数' },
  { title: '在线门禁设备', value: '0', bgColor: '#67c23a', icon: Monitor, desc: '直观显示在线的门禁设备情况' }
])

const attendanceData = ref([])

const barData = ref({
  labels: ['尾随', '黑名单', '非时段', '未戴口罩'],
  datasets: [{
    label: '异常次数',
    backgroundColor: '#409eff',
    data: [0, 0, 0, 0]
  }]
})

const doughnutData = ref({
  labels: ['计算机系', '外语系', '数学系', '物理系', '其他'],
  datasets: [{
    backgroundColor: ['#42A5F5', '#66BB6A', '#FFA726', '#EF5350', '#AB47BC'],
    data: [0, 0, 0, 0, 0]
  }]
})

const chartOptions = ref({
  responsive: true,
  maintainAspectRatio: false
})

const alerts = ref([])

let reportTimer = null

const loadData = async () => {
  try {
    const [statsRes, attRes, alertRes, alarmsRes] = await Promise.all([
      getReportStats(),
      getAttendanceData(),
      getReportAlerts(),
      getAlarmList({ limit: 200 })
    ])

    if (statsRes) {
      statCards.value[0].value = String(statsRes.totalPass ?? 0)
      statCards.value[1].value = String(statsRes.abnormalCount ?? 0)
      statCards.value[3].value = String(statsRes.onlineDevices ?? 0)
    }

    if (attRes && attRes.length > 0) {
      attendanceData.value = attRes
    } else {
      attendanceData.value = [
        { status: '正常通行', count: 0, percent: 0 },
        { status: '迟到', count: 0, percent: 0 },
        { status: '早退', count: 0, percent: 0 }
      ]
    }

    alerts.value = alertRes || []

    // 动态统计告警类型
    const alarmTypeCount = { '陌生人': 0, '黑名单': 0, '尾随闯入': 0, '强行闯入': 0 }
    if (alarmsRes && alarmsRes.length > 0) {
      alarmsRes.forEach(a => {
        const t = a.type || '陌生人'
        alarmTypeCount[t] = (alarmTypeCount[t] || 0) + 1
      })
    }
    statCards.value[2].value = String(alarmTypeCount['陌生人'] || 0)

    barData.value = {
      labels: ['陌生人', '黑名单', '尾随闯入', '强行闯入'],
      datasets: [{
        label: '事件数量',
        backgroundColor: ['#e6a23c', '#f56c6c', '#909399', '#409eff'],
        data: [
          alarmTypeCount['陌生人'] || 0,
          alarmTypeCount['黑名单'] || 0,
          alarmTypeCount['尾随闯入'] || 0,
          alarmTypeCount['强行闯入'] || 0
        ]
      }]
    }

  } catch (e) {
    console.error('加载报表数据失败:', e)
    ElMessage.error('数据加载失败，请确认后端服务已启动')
  }
}

onMounted(() => {
  loadData()
  reportTimer = setInterval(loadData, 8000)
})

onUnmounted(() => {
  if (reportTimer) clearInterval(reportTimer)
})

const fetchData = async () => {
  await loadData()
  ElMessage.success('数据已刷新')
}

const exportReport = () => {
  const rows = [
    ['统计项', '数值'],
    ['今日通行总人次', statCards.value[0].value],
    ['异常通行总数', statCards.value[1].value],
    ['陌生人出现次数', statCards.value[2].value],
    ['在线门禁设备', statCards.value[3].value],
    [''],
    ['异常类型', '数量'],
    ...barData.value.labels.map((l, i) => [l, String(barData.value.datasets[0].data[i])]),
    [''],
    ['时间', '人员', '地点', '类型', '状态'],
    ...alerts.value.map(a => [a.time, a.name, a.location, a.type, a.status])
  ]
  const csv = '\uFEFF' + rows.map(r => r.join(',')).join('\n')
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `报表_${new Date().toISOString().slice(0, 10)}.csv`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('报表已导出')
}
</script>

<style scoped>
.stat-card {
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.stat-card-body {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 20px 10px;
}

.stat-card-title {
  font-size: 13px;
  opacity: 0.85;
}

.stat-card-value {
  font-size: 32px;
  font-weight: 700;
  margin-top: 4px;
}

.stat-card-icon {
  opacity: 0.3;
}

.stat-card-footer {
  padding: 8px 20px 12px;
  font-size: 11px;
  opacity: 0.7;
  border-top: 1px solid rgba(255, 255, 255, 0.15);
}
</style>
