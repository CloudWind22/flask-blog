<template>
  <div class="create-article-container">
    <el-card class="create-article-card">
      <template #header>
        <div class="card-header">
          <h2>写文章</h2>
        </div>
      </template>
      <el-form :model="articleForm" :rules="rules" ref="articleFormRef" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="articleForm.title" placeholder="请输入文章标题"></el-input>
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="articleForm.content"
            type="textarea"
            placeholder="请输入文章内容"
            rows="10"
          ></el-input>
        </el-form-item>
        <el-form-item label="封面图片">
          <el-upload
            class="avatar-uploader"
            :auto-upload="false"
            :on-change="handleImageChange"
            :show-file-list="true"
            accept="image/*"
            :limit="1"
          >
            <el-button type="primary">选择图片</el-button>
            <template #tip>
              <div class="el-upload__tip">
                请上传图片文件
              </div>
            </template>
          </el-upload>
          <div v-if="imageFile" class="image-preview">
            <img :src="URL.createObjectURL(imageFile)" alt="预览" style="max-width: 200px; max-height: 200px;" />
          </div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="submitForm" :loading="loading">发布</el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../services/api'

const router = useRouter()
const articleFormRef = ref(null)
const loading = ref(false)

const articleForm = reactive({
  title: '',
  content: ''
})

const imageFile = ref(null)

const rules = {
  title: [
    { required: true, message: '请输入文章标题', trigger: 'blur' },
    { min: 3, max: 20, message: '标题长度在3-20之间', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入文章内容', trigger: 'blur' }
  ]
}

const handleImageChange = (file) => {
  imageFile.value = file.raw
}

const submitForm = async () => {
  try {
    await articleFormRef.value.validate()
    loading.value = true
    
    const formData = new FormData()
    formData.append('title', articleForm.title)
    formData.append('content', articleForm.content)
    
    if (imageFile.value) {
      formData.append('image', imageFile.value)
    }
    
    const response = await api.post('/api/articles', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    ElMessage.success('文章发布成功')
    router.push(`/article/${response.data.id}`)
  } catch (error) {
    console.error('发布失败', error)
    ElMessage.error('发布失败')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  articleFormRef.value.resetFields()
}
</script>

<style scoped>
.create-article-container {
  max-width: 800px;
  margin: 0 auto;
}

.create-article-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  text-align: center;
}

.card-header h2 {
  margin: 0;
  color: #409eff;
}

.el-form-item {
  margin-bottom: 20px;
}

.el-textarea {
  width: 100%;
}

.image-preview {
  margin-top: 10px;
}

.avatar-uploader {
  margin-bottom: 10px;
}
</style>