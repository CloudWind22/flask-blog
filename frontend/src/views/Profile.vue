<template>
  <div class="profile-container">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <h2>个人中心</h2>
        </div>
      </template>
      <div class="profile-info">
        <div class="avatar-container">
          <el-avatar :size="80" :src="avatarUrl" class="profile-avatar"></el-avatar>
          <input 
            type="file" 
            ref="fileInput" 
            class="avatar-upload-input" 
            accept="image/*" 
            @change="handleAvatarUpload"
          />
          <el-button type="primary" size="small" @click="$refs.fileInput.click()" class="avatar-upload-btn">
            上传头像
          </el-button>
        </div>
        <div class="user-info">
          <h3 class="username">{{ user.username }}</h3>
          <p class="email">{{ user.email }}</p>
          <p class="join-date">注册时间：{{ formatDate(user.create_at) }}</p>
        </div>
      </div>
      <div class="profile-stats">
        <el-statistic :value="articleCount" title="文章数"></el-statistic>
        <el-statistic :value="commentCount" title="评论数"></el-statistic>
        <el-statistic :value="likeCount" title="获赞数"></el-statistic>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '../store/auth'
import api from '../services/api'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const user = computed(() => authStore.user)
const articleCount = ref(0)
const commentCount = ref(0)
const likeCount = ref(0)

const avatarUrl = computed(() => {
  // 如果用户有头像，使用用户上传的头像
  if (user.value?.avatar) {
    return `http://localhost:5000/uploads/${user.value.avatar}`
  }
  // 否则生成基于用户名的头像
  const username = user.value?.username || 'User'
  const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399']
  const colorIndex = username.charCodeAt(0) % colors.length
  const color = colors[colorIndex]
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(username)}&background=${color.replace('#', '')}&color=fff`
})

const handleAvatarUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  try {
    const formData = new FormData()
    formData.append('avatar', file)

    const response = await api.post('/api/users/me/avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    // 更新用户信息中的头像字段
    authStore.user = {
      ...authStore.user,
      avatar: response.data.avatar
    }

    ElMessage.success('头像上传成功')
  } catch (error) {
    console.error('头像上传失败', error)
    ElMessage.error('头像上传失败')
  }
}

const fetchUserStats = async () => {
  try {
    // 这里可以根据需要实现获取用户统计数据的API
    // 暂时使用模拟数据
    articleCount.value = 5
    commentCount.value = 12
    likeCount.value = 23
  } catch (error) {
    console.error('获取用户统计数据失败')
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  fetchUserStats()
})
</script>

<style scoped>
.profile-container {
  max-width: 600px;
  margin: 0 auto;
}

.profile-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  text-align: center;
}

.card-header h2 {
  margin: 0;
  color: #409eff;
}

.profile-info {
  display: flex;
  align-items: center;
  margin: 30px 0;
}

.avatar-container {
  position: relative;
  margin-right: 30px;
}

.profile-avatar {
  cursor: pointer;
}

.avatar-upload-input {
  display: none;
}

.avatar-upload-btn {
  position: absolute;
  bottom: -25px;
  left: 50%;
  transform: translateX(-50%);
}

.user-info h3 {
  margin: 0 0 10px 0;
  font-size: 20px;
  color: #303133;
}

.user-info p {
  margin: 5px 0;
  color: #606266;
}

.profile-stats {
  display: flex;
  justify-content: space-around;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.el-statistic {
  text-align: center;
}

.el-statistic__value {
  font-size: 24px;
  color: #409eff;
}

.el-statistic__label {
  font-size: 14px;
  color: #909399;
}
</style>