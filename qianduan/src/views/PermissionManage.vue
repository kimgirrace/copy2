<template>
  <div class="page-container">
    <div class="page-header">
      <h2>
        <el-icon :size="22" color="#409eff"><Lock /></el-icon>
        权限管理
      </h2>
      <el-breadcrumb>
        <el-breadcrumb-item>首页</el-breadcrumb-item>
        <el-breadcrumb-item>权限管理</el-breadcrumb-item>
      </el-breadcrumb>
    </div>

    <el-row :gutter="20">
      <el-col :lg="10" :md="24" style="margin-bottom:20px">
        <el-card shadow="never" class="section-card">
          <template #header>
            <span>用户权限列表</span>
          </template>

          <el-row :gutter="8" style="margin-bottom:14px">
            <el-col :span="12">
              <el-input v-model="searchQuery" placeholder="搜索姓名/ID..." size="small" clearable />
            </el-col>
            <el-col :span="12">
              <el-select v-model="filterRole" placeholder="所有身份" size="small" style="width:100%" clearable>
                <el-option label="学生" value="学生" />
                <el-option label="教师" value="教师" />
                <el-option label="访客" value="访客" />
              </el-select>
            </el-col>
          </el-row>

          <el-table
            :data="filteredUsers"
            stripe
            highlight-current-row
            style="width:100%"
            @row-click="selectUser"
            size="small"
            max-height="380"
          >
            <el-table-column type="index" label="#" width="50" />
            <el-table-column prop="name" label="姓名" width="90" />
            <el-table-column label="身份" width="80">
              <template #default="{ row }">
                <el-tag type="info" size="small" effect="plain">{{ row.role }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="permissions.area" label="通行区域" />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button size="small" link type="primary" @click.stop="selectUser(row)">编辑</el-button>
              </template>
            </el-table-column>
          </el-table>

          <el-alert type="info" :closable="false" style="margin-top:12px" show-icon>
            <template #title>
              <span style="font-size:12px">点击行选中用户以配置权限</span>
            </template>
          </el-alert>
        </el-card>
      </el-col>

      <el-col :lg="14" :md="24">
        <el-card shadow="never" class="section-card" style="margin-bottom:20px">
          <template #header>
            <span>权限配置编辑</span>
          </template>

          <div v-if="selectedUser">
            <p class="edit-user-label">
              当前编辑用户：<strong>{{ selectedUser.name }}</strong> ({{ selectedUser.role }})
            </p>

            <el-row :gutter="16">
              <el-col :span="12">
                <label class="form-label">通行区域</label>
                <el-select v-model="selectedUser.permissions.area" style="width:100%" size="small">
                  <el-option label="校门" value="校门" />
                  <el-option label="教学楼" value="教学楼" />
                  <el-option label="宿舍" value="宿舍" />
                  <el-option label="实验室" value="实验室" />
                  <el-option label="全区域" value="全区域" />
                </el-select>
              </el-col>
              <el-col :span="12">
                <label class="form-label">通行时段</label>
                <el-select v-model="selectedUser.permissions.time" style="width:100%" size="small">
                  <el-option label="全天" value="全天" />
                  <el-option label="上课时间" value="上课时间" />
                  <el-option label="就寝时间" value="就寝时间" />
                  <el-option label="禁止通行" value="禁止通行" />
                </el-select>
              </el-col>
            </el-row>

            <div style="margin-top:14px">
              <label class="form-label">账号状态</label>
              <el-radio-group v-model="selectedUser.permissions.status" size="small">
                <el-radio-button value="启用">启用</el-radio-button>
                <el-radio-button value="禁用">禁用</el-radio-button>
                <el-radio-button value="临时授权">临时授权</el-radio-button>
              </el-radio-group>
            </div>

            <el-alert type="info" :closable="false" show-icon style="margin-top:14px">
              <template #title>
                <span style="font-size:12px">对单个用户的权限进行精细化配置，修改后需点击下方"保存修改"生效</span>
              </template>
            </el-alert>
          </div>
          <div v-else class="empty-hint">
            <el-icon :size="36" color="#dcdfe6"><UserFilled /></el-icon>
            <p style="margin-top:8px">请在左侧列表中选择一个用户</p>
          </div>
        </el-card>

        <el-card shadow="never" class="section-card" style="margin-bottom:20px">
          <template #header>
            <span>批量操作与临时授权</span>
          </template>
          <div style="display:flex;gap:12px;justify-content:center">
            <el-button type="primary" plain :icon="Upload">批量导入</el-button>
            <el-button type="primary" plain :icon="Download">批量导出</el-button>
            <el-button type="warning" :icon="Timer">临时访客授权</el-button>
          </div>
          <p style="text-align:center;color:#909399;font-size:12px;margin:10px 0 0">
            支持上传Excel名单批量分配权限，或生成限时通行码
          </p>
        </el-card>

        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="flex-between">
              <span>权限变更日志</span>
              <el-button size="small" plain>导出审计日志</el-button>
            </div>
          </template>
          <el-table :data="logs" stripe size="small" style="width:100%">
            <el-table-column prop="time" label="时间" width="150" />
            <el-table-column prop="operator" label="操作人" width="100" />
            <el-table-column prop="type" label="操作类型" width="100" />
            <el-table-column prop="targetUser" label="用户" width="90" />
            <el-table-column prop="content" label="变更内容" />
            <el-table-column label="结果" width="80">
              <template #default="{ row }">
                <el-tag :type="row.result === '成功' ? 'success' : 'danger'" size="small" effect="light">
                  {{ row.result }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <div class="bottom-action-bar">
      <el-button :icon="CloseBold" @click="resetChanges">取消修改</el-button>
      <el-button :icon="RefreshRight" plain @click="refreshList">刷新列表</el-button>
      <el-button type="primary" :icon="Check" @click="saveChanges">保存修改</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Lock, UserFilled, Upload, Download, Timer, CloseBold, RefreshRight, Check } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getUserList, savePermission, getPermissionLogs } from '@/api'

const searchQuery = ref('')
const filterRole = ref('')
const selectedUser = ref(null)
const originalUserState = ref(null)

const users = ref([])
const logs = ref([])

const filteredUsers = computed(() =>
  users.value.filter(u => {
    const matchSearch = u.name.includes(searchQuery.value)
    const matchRole = filterRole.value ? u.role === filterRole.value : true
    return matchSearch && matchRole
  })
)

const loadData = async () => {
  try {
    const [userRes, logRes] = await Promise.all([
      getUserList(),
      getPermissionLogs()
    ])
    const rawUsers = userRes || []
    users.value = rawUsers.map(u => ({
      id: u.id,
      name: u.name,
      role: u.role,
      permissions: u.permissions || { area: '校门/宿舍', time: '全天', status: '启用' }
    }))
    logs.value = logRes || []
  } catch (e) {
    console.error('加载权限数据失败:', e)
    ElMessage.error('数据加载失败，请检查后端服务')
  }
}

onMounted(loadData)

const selectUser = (user) => {
  selectedUser.value = JSON.parse(JSON.stringify(user))
  originalUserState.value = JSON.parse(JSON.stringify(user))
}

const saveChanges = async () => {
  if (!selectedUser.value) return
  try {
    await savePermission(selectedUser.value)

    const index = users.value.findIndex(u => u.id === selectedUser.value.id)
    if (index !== -1) {
      users.value[index] = JSON.parse(JSON.stringify(selectedUser.value))
    }
    logOperation()
    ElMessage.success('权限已保存并同步至闸机')
  } catch (e) {
    ElMessage.error('保存失败: ' + (e.message || '请检查网络'))
  }
}

const logOperation = () => {
  logs.value.unshift({
    time: new Date().toLocaleString(),
    operator: '当前管理员',
    type: '权限修改',
    targetUser: selectedUser.value.name,
    content: `更新为${selectedUser.value.permissions.area}`,
    result: '成功'
  })
}

const resetChanges = () => {
  if (originalUserState.value) {
    selectedUser.value = JSON.parse(JSON.stringify(originalUserState.value))
  }
}

const refreshList = () => {
  loadData()
  ElMessage.success('列表已刷新')
}
</script>

<style scoped>
.edit-user-label {
  margin-bottom: 14px;
  font-size: 14px;
  color: #606266;
}

.form-label {
  display: block;
  margin-bottom: 6px;
  font-size: 13px;
  color: #606266;
  font-weight: 500;
}
</style>
