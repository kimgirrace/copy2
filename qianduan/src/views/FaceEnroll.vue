<template>
  <div class="page-container">
    <div class="page-header" style="justify-content:center;flex-direction:column;gap:6px;border-bottom:none">
      <h2>
        <el-icon :size="24" color="#409eff"><UserFilled /></el-icon>
        人脸录入界面
      </h2>
      <p style="color:#909399;font-size:13px;margin:0">用于采集新用户的人脸图像及基础信息</p>
    </div>

    <el-row :gutter="24">
      <el-col :md="10" :sm="24" style="margin-bottom:20px">
        <el-card shadow="never" class="section-card" :body-style="{ padding: '24px', display:'flex', flexDirection:'column', alignItems:'center' }">
          <el-button
            v-if="!isRecording"
            type="success"
            size="large"
            :icon="VideoCamera"
            round
            @click="startEnrollment"
            class="start-btn"
          >
            开始录入
          </el-button>

          <div class="image-upload-box" :style="{ minHeight: isRecording ? '320px' : '200px' }">
            <div v-if="!imageSrc" class="upload-placeholder">
              <el-icon :size="48" color="#c0c4cc"><Picture /></el-icon>
              <span style="color:#c0c4cc;margin-top:12px">
                {{ isRecording ? '点击拍照或上传照片（可多选 3-5 张更佳）' : '请先点击"开始录入"' }}
              </span>
              <div v-if="isRecording" style="margin-top:16px;display:flex;gap:10px">
                <el-button :icon="Camera" @click="openCamera">拍照</el-button>
                <el-button :icon="Upload" @click="triggerFileInput">上传图片</el-button>
                <input
                  ref="fileInputRef"
                  type="file"
                  accept="image/*"
                  multiple
                  style="display:none"
                  @change="onNativeFileChange"
                />
              </div>
            </div>
            <div v-if="imageFiles.length > 0" class="preview-area">
              <img :src="imageSrc" alt="预览" />
              <span class="file-count">已选 {{ imageFiles.length }} 张</span>
              <el-button
                type="danger"
                :icon="Close"
                circle
                size="small"
                class="remove-btn"
                @click="removeAllImages"
              />
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :md="14" :sm="24">
        <el-card shadow="never" class="section-card" style="background:#f0fdfd">
          <template #header>
            <span>输入个人信息</span>
          </template>
          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-width="80px"
            label-position="right"
            size="large"
          >
            <el-form-item label="姓名" prop="name">
              <el-input v-model="form.name" placeholder="请输入真实姓名" clearable />
            </el-form-item>
            <el-form-item label="性别" prop="gender">
              <el-select v-model="form.gender" placeholder="请选择性别" style="width:100%">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
              </el-select>
            </el-form-item>
            <el-form-item label="身份" prop="role">
              <el-select v-model="form.role" placeholder="请选择身份类型" style="width:100%">
                <el-option label="学生" value="学生" />
                <el-option label="教师" value="教师" />
                <el-option label="访客" value="访客" />
                <el-option label="教职工" value="教职工" />
              </el-select>
            </el-form-item>
            <el-form-item label="学号/工号" prop="identity">
              <el-input v-model="form.identity" placeholder="请输入学号或工号" clearable />
            </el-form-item>
            <el-form-item>
              <el-button
                type="success"
                size="large"
                :icon="Check"
                :disabled="imageFiles.length === 0"
                @click="submitEnrollment"
                style="width:100%"
              >
                确认录入
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { UserFilled, VideoCamera, Picture, Camera, Upload, Close, Check } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { submitEnrollment as apiSubmit } from '@/api'

const isRecording = ref(false)
const imageSrc = ref('')
const imageFiles = ref([])
const formRef = ref(null)
const fileInputRef = ref(null)
const submitting = ref(false)

const form = reactive({
  name: '',
  gender: '',
  role: '',
  identity: ''
})

const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  role: [{ required: true, message: '请选择身份', trigger: 'change' }],
  identity: [{ required: true, message: '请输入学号或工号', trigger: 'blur' }]
}

const startEnrollment = () => {
  isRecording.value = true
}

const openCamera = () => {
  ElMessage.info('此处将调用浏览器摄像头进行拍照')
}

const triggerFileInput = () => {
  fileInputRef.value?.click()
}

const onNativeFileChange = (e) => {
  const files = Array.from(e.target.files || [])
  if (files.length === 0) return
  imageFiles.value = files
  imageSrc.value = URL.createObjectURL(files[0])
  ElMessage.success(`已选择 ${files.length} 张图片`)
}

const removeAllImages = () => {
  imageSrc.value = ''
  imageFiles.value = []
  if (fileInputRef.value) fileInputRef.value.value = ''
}

const submitEnrollment = async () => {
  if (imageFiles.value.length === 0) {
    ElMessage.warning('请先上传人脸图像')
    return
  }
  if (!formRef.value) return
  try {
    await formRef.value.validate()
    submitting.value = true
    const roleMap = { '学生': 'student', '教师': 'teacher', '访客': 'visitor', '教职工': 'staff' }
    await apiSubmit({
      name: form.name,
      gender: form.gender,
      role: roleMap[form.role] || 'student',
      student_id: form.identity
    }, imageFiles.value)
    ElMessage.success(`录入成功！姓名: ${form.name}  身份: ${form.role} (${imageFiles.value.length}张)`)
    imageSrc.value = ''
    imageFiles.value = []
    form.name = ''
    form.gender = ''
    form.role = ''
    form.identity = ''
    isRecording.value = false
    formRef.value.resetFields()
    if (fileInputRef.value) fileInputRef.value.value = ''
  } catch (e) {
    const msg = e instanceof Error ? e.message : '请检查网络连接'
    ElMessage.error('录入失败: ' + msg)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.start-btn {
  margin-bottom: 20px;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.image-upload-box {
  position: relative;
}

.remove-btn {
  position: absolute;
  top: 8px;
  right: 8px;
}

.preview-area {
  position: relative;
  width: 100%;
}

.preview-area img {
  width: 100%;
  max-height: 280px;
  object-fit: contain;
}

.file-count {
  position: absolute;
  bottom: 8px;
  left: 8px;
  background: rgba(0,0,0,0.6);
  color: #fff;
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 12px;
}
</style>
