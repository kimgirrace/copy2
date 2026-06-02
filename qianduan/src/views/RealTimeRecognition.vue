<template>
  <div class="page-container">
    <div class="page-header">
      <h2>
        <el-icon :size="22" color="#00b8d4"><VideoCamera /></el-icon>
        实时识别监控中心
      </h2>
      <div class="header-tags">
        <el-tag type="info" effect="dark" round class="nav-tag">
          <el-icon><VideoCamera /></el-icon> 实时识别
        </el-tag>
        <el-button size="small" :icon="Upload" @click="triggerVideoInput" type="primary" plain>更换视频</el-button>
        <input ref="videoInputRef" type="file" accept="video/*" style="display:none" @change="onVideoFileChange" />
      </div>
    </div>

    <el-row :gutter="20" class="main-row">
      <el-col :lg="14" :md="24">
        <el-card shadow="never" class="section-card">
          <template #header>
            <span>实时识别监控</span>
          </template>
          <div class="video-box" style="height:420px">
            <video
              v-if="!videoError"
              ref="videoPlayerRef"
              :src="videoStreamUrl"
              crossorigin="anonymous"
              autoplay
              loop
              muted
              playsinline
              class="video-el"
              @loadeddata="videoReady = true; videoLoading = false"
              @error="videoReady = false; videoLoading = false; videoError = true"
            />
            <div v-else class="video-placeholder">
              <el-icon :size="56" color="#f56c6c"><VideoCamera /></el-icon>
              <span style="font-size:16px;color:#f56c6c">视频流加载失败</span>
              <span style="font-size:12px;color:#909399">请确认后端服务已启动 (python main.py)</span>
            </div>
            <el-tag v-if="videoReady" type="danger" effect="dark" class="rec-tag pulse-dot">REC</el-tag>
          </div>
          <canvas ref="captureCanvas" style="display:none" width="640" height="480" />
          <div class="video-footer">
            <span>状态: <span :style="{ color: videoError ? '#f56c6c' : videoReady ? '#67c23a' : '#e6a23c', fontWeight:600 }">
              {{ videoError ? '离线' : videoReady ? '正常' : '连接中' }}
            </span></span>
            <span>视频流: <span style="color:#409eff;font-weight:600">{{ videoReady ? '播放中' : '加载中' }}</span></span>
          </div>
        </el-card>
      </el-col>

      <el-col :lg="10" :md="24">
        <el-card shadow="never" class="section-card" style="height:480px">
          <template #header>
            <span>识别结果</span>
          </template>
          <el-table :data="results" stripe size="small" style="width:100%" v-loading="resultsLoading">
            <el-table-column prop="name" label="姓名" width="90" />
            <el-table-column prop="type" label="身份" width="80" />
            <el-table-column label="通行状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.passType === 'allowed' ? 'success' : 'danger'" size="small" effect="light">
                  {{ row.passType === 'allowed' ? '允许通行' : '禁止通行' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="time" label="时间" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span>今日通行总计</span>
      </template>
      <el-row :gutter="16" class="stat-row">
        <el-col :xs="12" :sm="6" v-for="item in statItems" :key="item.label">
          <div class="mini-stat-card" :style="{ borderLeftColor: item.color }">
            <span class="mini-stat-label">{{ item.label }}</span>
            <span class="mini-stat-value" :style="{ color: item.color }">{{ item.value }}</span>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { VideoCamera, Upload } from '@element-plus/icons-vue'
import { getRecognitionResults, getTodayStats, getVideoStreamUrl, recognizeFrame, uploadVideo } from '@/api'
import { ElMessage } from 'element-plus'

const videoPlayerRef = ref(null)
const captureCanvas = ref(null)
const videoInputRef = ref(null)
const videoReady = ref(false)
const videoLoading = ref(true)
const videoError = ref(false)

const results = ref([])
const resultsLoading = ref(true)
const recognizing = ref(false)
const lastResultName = ref('')

const videoStreamUrl = ref(getVideoStreamUrl())

const triggerVideoInput = () => {
  videoInputRef.value?.click()
}

const onVideoFileChange = async (e) => {
  const file = e.target.files?.[0]
  if (!file) return
  try {
    ElMessage.info('正在上传视频...')
    await uploadVideo(file)
    videoReady.value = false
    videoLoading.value = true
    videoError.value = false
    videoStreamUrl.value = getVideoStreamUrl() + '?t=' + Date.now()
    ElMessage.success('视频已更换，重新加载中')
  } catch (err) {
    ElMessage.error('视频上传失败')
  }
}

const statItems = ref([
  { label: '通行人次', value: '--', color: '#00b8d4' },
  { label: '正常通行', value: '--', color: '#67c23a' },
  { label: '异常事件', value: '--', color: '#e6a23c' },
  { label: '禁止通行', value: '--', color: '#f56c6c' }
])

let timer = null
let recogTimer = null

const getNowTime = () => {
  const d = new Date()
  return d.toTimeString().slice(0, 8)
}

const captureAndRecognize = async () => {
  const video = videoPlayerRef.value
  const canvas = captureCanvas.value
  if (!video || !canvas || video.readyState < 2) return
  if (recognizing.value) return

  try {
    const ctx = canvas.getContext('2d')
    canvas.width = video.videoWidth || 640
    canvas.height = video.videoHeight || 480
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height)

    const base64 = canvas.toDataURL('image/jpeg', 0.9)
    const pureBase64 = base64.split(',')[1]

    recognizing.value = true
    const res = await recognizeFrame(pureBase64, '主校门')

    const newRecord = {
      name: res.name || '未识别',
      type: res.pass_type === 'allowed' ? '已注册用户' : '陌生人',
      passType: res.pass_type || 'denied',
      time: getNowTime()
    }

    results.value.unshift(newRecord)
    if (results.value.length > 50) results.value.pop()

    if (res.name && res.name !== '未知人员' && res.name !== lastResultName.value) {
      lastResultName.value = res.name
      const type = res.pass_type === 'allowed' ? 'success' : 'error'
      ElMessage({ message: res.message || res.name, type, duration: 1500, showClose: true, offset: 80 })
    }

    loadStats()
  } catch (e) {
    console.error('识别失败:', e.message || e)
    if (results.value.length === 0) {
      ElMessage.warning('识别服务连接中，请确认后端已启动')
    }
  } finally {
    recognizing.value = false
  }
}

const loadStats = async () => {
  try {
    const res = await getTodayStats()
    if (res) {
      statItems.value[0].value = String(res.total ?? 0)
      statItems.value[1].value = String(res.normal ?? 0)
      statItems.value[2].value = String(res.abnormal ?? 0)
      statItems.value[3].value = String(res.denied ?? 0)
    }
  } catch (e) {
    console.error('刷新统计失败:', e)
  }
}

const loadData = async () => {
  try {
    const recRes = await getRecognitionResults()
    if (recRes && recRes.length > 0) {
      results.value = recRes
    }
    resultsLoading.value = false
    await loadStats()
  } catch (e) {
    console.error('加载实时数据失败:', e)
    resultsLoading.value = false
  }
}

onMounted(() => {
  loadData()
  timer = setInterval(loadData, 8000)
  recogTimer = setInterval(captureAndRecognize, 3000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
  if (recogTimer) clearInterval(recogTimer)
})
</script>

<style scoped>
.main-row {
  margin-bottom: 20px;
}

.header-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.nav-tag {
  cursor: default;
}

.video-box {
  position: relative;
  overflow: hidden;
  background: #1a1a2e;
  border-radius: 0;
}

.video-el {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.video-placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #fff;
  gap: 8px;
}

.rec-tag {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 10;
}

.video-footer {
  display: flex;
  justify-content: space-between;
  padding: 12px 16px;
  font-size: 14px;
  color: #606266;
  background: #fafafa;
  border-radius: 0 0 8px 8px;
}

.stat-row {
  text-align: center;
}

.mini-stat-card {
  background: #f8f9fc;
  border-radius: 8px;
  padding: 20px 12px;
  border-left: 4px solid;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.mini-stat-label {
  font-size: 13px;
  color: #909399;
}

.mini-stat-value {
  font-size: 28px;
  font-weight: 700;
}
</style>
