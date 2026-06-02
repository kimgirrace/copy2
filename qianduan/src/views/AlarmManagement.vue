<template>
  <div class="page-container">
    <div class="page-header">
      <h2>
        <el-icon :size="22" color="#f56c6c"><WarningFilled /></el-icon>
        异常告警界面
      </h2>
      <el-button-group>
        <el-button size="small" plain @click="$router.push('/recognition')">实时监控</el-button>
        <el-button size="small" plain @click="$router.push('/report')">报表统计</el-button>
        <el-button size="small" type="primary">告警管理</el-button>
      </el-button-group>
    </div>

    <el-alert
      v-if="loadError"
      title="无法加载告警数据，请确认后端服务已启动"
      type="warning"
      show-icon
      :closable="false"
      class="alarm-banner"
    />

    <el-alert
      v-if="hasActiveCriticalAlarm"
      :title="`紧急告警！${latestCriticalAlarm.identity} - ${latestCriticalAlarm.location}`"
      type="error"
      show-icon
      :closable="false"
      class="alarm-banner"
    />

    <el-row :gutter="20">
      <el-col :lg="14" :md="24" style="margin-bottom:20px">
        <el-card shadow="never" class="section-card">
          <template #header>
            <span>异常告警列表</span>
          </template>
          <el-table :data="alarmList" stripe highlight-current-row @row-click="openDetail" style="width:100%" size="small">
            <el-table-column prop="id" label="事件ID" width="140" />
            <el-table-column prop="identity" label="人员身份" />
            <el-table-column label="异常类型" width="110">
              <template #default="{ row }">
                <el-tag type="warning" effect="light" size="small">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="time" label="时间" width="110" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag
                  :type="row.status === '未处理' ? 'danger' : row.status === '已处理' ? 'success' : 'info'"
                  size="small"
                  effect="light"
                >
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="alarmList.length === 0" class="empty-hint">
            <el-icon :size="40"><FolderOpened /></el-icon>
            <p>暂无异常告警记录</p>
          </div>
        </el-card>
      </el-col>

      <el-col :lg="10" :md="24">
        <el-card shadow="never" class="section-card">
          <template #header>
            <span>告警操作处理</span>
          </template>

          <el-row :gutter="8" style="margin-bottom:16px">
            <el-col :span="12">
              <el-select v-model="filters.type" placeholder="异常类型" size="small" style="width:100%" clearable>
                <el-option label="陌生人" value="陌生人" />
                <el-option label="黑名单" value="黑名单" />
                <el-option label="尾随闯入" value="尾随闯入" />
                <el-option label="强行闯入" value="强行闯入" />
              </el-select>
            </el-col>
            <el-col :span="12">
              <el-select v-model="filters.status" placeholder="处理状态" size="small" style="width:100%" clearable>
                <el-option label="未处理" value="未处理" />
                <el-option label="已处理" value="已处理" />
                <el-option label="已忽略" value="已忽略" />
              </el-select>
            </el-col>
            <el-col :span="24" style="margin-top:8px">
              <el-button type="primary" size="small" style="width:100%" :icon="Search" @click="applyFilters">执行筛选</el-button>
            </el-col>
          </el-row>

          <el-divider />

          <div v-if="selectedAlarm">
            <div class="detail-header">
              <span>异常事件详情 #{{ selectedAlarm.id }}</span>
              <el-button :icon="Close" link @click="selectedAlarm = null" />
            </div>

            <el-row :gutter="16">
              <el-col :span="10">
                <div class="snapshot-box">
                  <el-icon :size="40" color="#909399"><Picture /></el-icon>
                  <span style="color:#909399;font-size:12px;margin-top:6px">抓拍画面</span>
                </div>
              </el-col>
              <el-col :span="14">
                <el-descriptions :column="1" size="small" border>
                  <el-descriptions-item label="事件编号">#{{ selectedAlarm.id }}</el-descriptions-item>
                  <el-descriptions-item label="发生时间">{{ selectedAlarm.time }}</el-descriptions-item>
                  <el-descriptions-item label="监控点位">{{ selectedAlarm.location }}</el-descriptions-item>
                  <el-descriptions-item label="异常类型">
                    <el-tag type="danger" size="small">{{ selectedAlarm.type }}</el-tag>
                  </el-descriptions-item>
                </el-descriptions>
              </el-col>
            </el-row>

            <div style="margin-top:12px">
              <span style="font-size:13px;color:#606266">备注：</span>
              <el-input type="textarea" :rows="2" size="small" placeholder="请输入处理备注..." style="margin-top:4px" />
            </div>

            <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:14px">
              <el-button size="small" @click="selectedAlarm = null">关闭</el-button>
              <el-button type="success" size="small" :icon="Check" @click="handleAlarm('processed')">标记已处理</el-button>
              <el-button type="danger" size="small" :icon="Close" @click="handleAlarm('ignored')">确认为误报</el-button>
            </div>
          </div>

          <div v-else class="empty-hint">
            <el-icon :size="36" color="#dcdfe6"><WarningFilled /></el-icon>
            <p style="margin-top:8px">点击左侧告警记录查看详情</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { WarningFilled, Search, Close, Check, Picture } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getAlarmList, handleAlarmAction } from '@/api'

const alarmList = ref([])
const filters = reactive({ type: '', status: '' })
const selectedAlarm = ref(null)
const loading = ref(false)
const loadError = ref(false)

const hasActiveCriticalAlarm = computed(() =>
  alarmList.value.some(a => a.status === '未处理' && (a.type === '黑名单' || a.type === '强行闯入'))
)

const latestCriticalAlarm = computed(() =>
  alarmList.value.find(a => a.status === '未处理' && (a.type === '黑名单' || a.type === '强行闯入')) || {}
)

let refreshTimer = null

const loadAlarms = async () => {
  try {
    loadError.value = false
    const params = {}
    if (filters.type) params.type = filters.type
    if (filters.status) params.status = filters.status
    const data = await getAlarmList(params)
    alarmList.value = data || []
  } catch (e) {
    console.error('加载告警列表失败:', e)
    loadError.value = true
  }
}

onMounted(() => {
  loadAlarms()
  refreshTimer = setInterval(loadAlarms, 5000)
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})

const openDetail = (alarm) => {
  selectedAlarm.value = { ...alarm }
}

const applyFilters = () => {
  loadAlarms()
  ElMessage.info(`已按类型[${filters.type}]和状态[${filters.status}]筛选`)
}

const handleAlarm = async (action) => {
  if (!selectedAlarm.value) return
  try {
    loading.value = true
    const rawId = selectedAlarm.value.id
    const numericId = typeof rawId === 'string' && rawId.length > 3
      ? parseInt(rawId.substring(rawId.length - 3), 10)
      : rawId

    await handleAlarmAction(numericId, action)
    const target = alarmList.value.find(a => a.id === selectedAlarm.value.id)
    if (target) {
      target.status = action === 'processed' ? '已处理' : '已忽略'
    }
    selectedAlarm.value = null
    ElMessage.success('操作完成')
  } catch (e) {
    ElMessage.error('操作失败: ' + (e.message || '请检查网络'))
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.alarm-banner {
  margin-bottom: 20px;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 12px;
  font-size: 15px;
}

.snapshot-box {
  width: 100%;
  height: 140px;
  background: #f5f7fa;
  border-radius: 6px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin-bottom: 10px;
}
</style>
