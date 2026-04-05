<template>
  <div class="home-container">
    <el-card class="article-list-card">
      <template #header>
        <div class="card-header">
          <h2>文章列表</h2>
        </div>
      </template>
      <div v-if="loading" class="loading-container">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载中...</span>
      </div>
      <div v-else-if="articles.length === 0" class="empty-container">
        <el-empty description="暂无文章" />
        <el-button type="primary" @click="router.push('/create')">写文章</el-button>
      </div>
      <div v-else class="article-list">
        <el-card 
          v-for="article in articles" 
          :key="article.id" 
          class="article-item"
          shadow="hover"
        >
          <template #header>
            <div class="article-header">
              <h3 class="article-title">
                <el-link type="primary" @click="goToArticle(article.id)">{{ article.title }}</el-link>
              </h3>
              <div class="author-info">
                <el-avatar :size="30" :src="getAuthorAvatar(article.author_avatar, article.author)"></el-avatar>
                <span class="article-author">{{ article.author }}</span>
              </div>
            </div>
          </template>
          <div class="article-content">{{ article.content.substring(0, 100) }}...</div>
          <div class="article-footer">
            <span class="article-date">{{ formatDate(article.create_at) }}</span>
            <div class="article-actions">
              <el-button size="small" @click="goToArticle(article.id)">查看</el-button>
              <el-button size="small" type="primary" v-if="isAuthor(article.author)" @click="goToEdit(article.id)">编辑</el-button>
              <el-button size="small" type="danger" v-if="isAuthor(article.author)" @click="deleteArticle(article.id)">删除</el-button>
            </div>
          </div>
        </el-card>
      </div>
      <div v-if="!loading && articles.length > 0" class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[5, 10, 20]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import { useAuthStore } from '../store/auth'
import api from '../services/api'

const router = useRouter()
const authStore = useAuthStore()
const loading = ref(false)
const articles = ref([])
const currentPage = ref(1)
const pageSize = ref(5)
const total = ref(0)

const user = computed(() => authStore.user)

const isAuthor = (authorName) => {
  return user.value && user.value.username === authorName
}

const fetchArticles = async () => {
  try {
    loading.value = true
    const response = await api.get('/api/articles', {
      params: {
        page: currentPage.value,
        per_page: pageSize.value
      }
    })
    articles.value = response.data.articles
    total.value = response.data.pagination.total_items
  } catch (error) {
    ElMessage.error('获取文章列表失败')
  } finally {
    loading.value = false
  }
}

const deleteArticle = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这篇文章吗？', '删除确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await api.delete(`/api/articles/${id}`)
    ElMessage.success('删除成功')
    fetchArticles()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const goToArticle = (id) => {
  router.push(`/article/${id}`)
}

const goToEdit = (id) => {
  router.push(`/edit/${id}`)
}

const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  fetchArticles()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  fetchArticles()
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getAuthorAvatar = (avatar, username) => {
  if (avatar) {
    return `http://localhost:5000/uploads/${avatar}`
  }
  // 生成基于用户名的默认头像
  const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399']
  const colorIndex = username.charCodeAt(0) % colors.length
  const color = colors[colorIndex]
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(username)}&background=${color.replace('#', '')}&color=fff`
}

onMounted(() => {
  fetchArticles()
})
</script>

<style scoped>
.home-container {
  max-width: 800px;
  margin: 0 auto;
}

.article-list-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  text-align: center;
}

.card-header h2 {
  margin: 0;
  color: #409eff;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px;
}

.empty-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px;
}

.article-list {
  margin-top: 20px;
}

.article-item {
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.article-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.article-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.article-title {
  margin: 0;
  font-size: 18px;
}

.author-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.article-author {
  font-size: 14px;
  color: #909399;
}

.article-content {
  margin: 10px 0;
  line-height: 1.6;
  color: #606266;
}

.article-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 15px;
  font-size: 14px;
  color: #909399;
}

.article-actions {
  display: flex;
  gap: 10px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>