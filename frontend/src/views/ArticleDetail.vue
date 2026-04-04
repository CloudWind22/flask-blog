<template>
  <div class="article-detail-container">
    <el-card class="article-card" v-if="!loading">
      <template #header>
        <div class="article-header">
          <h2 class="article-title">{{ article.title }}</h2>
          <div class="article-meta">
            <span class="article-author">{{ article.author }}</span>
            <span class="article-date">{{ formatDate(article.create_at) }}</span>
          </div>
        </div>
      </template>
      <div class="article-content">
        {{ article.content }}
      </div>
      <div class="article-actions">
        <el-button 
          :type="article.is_liked ? 'primary' : 'default'"
          @click="toggleLike"
          :loading="likeLoading"
        >
          <el-icon v-if="article.is_liked"><Star /></el-icon>
          <el-icon v-else><StarFilled /></el-icon>
          {{ article.like_count }} 点赞
        </el-button>
        <el-button type="primary" @click="showCommentDialog = true">评论</el-button>
      </div>
    </el-card>
    
    <!-- 评论列表 -->
    <el-card class="comments-card" v-if="!loading">
      <template #header>
        <div class="card-header">
          <h3>评论 ({{ comments.length }})</h3>
        </div>
      </template>
      <div v-if="comments.length === 0" class="empty-comments">
        <el-empty description="暂无评论" />
      </div>
      <div v-else class="comments-list">
        <el-card 
          v-for="comment in comments" 
          :key="comment.id" 
          class="comment-item"
        >
          <div class="comment-header">
            <span class="comment-author">{{ comment.author }}</span>
            <span class="comment-date">{{ formatDate(comment.create_at) }}</span>
          </div>
          <div class="comment-content">{{ comment.content }}</div>
        </el-card>
      </div>
      <div class="pagination-container" v-if="comments.length > 0">
        <el-pagination
          v-model:current-page="commentPage"
          v-model:page-size="commentPageSize"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="totalComments"
          @size-change="handleCommentSizeChange"
          @current-change="handleCommentCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 评论对话框 -->
    <el-dialog
      v-model="showCommentDialog"
      title="发表评论"
      width="500px"
    >
      <el-form :model="commentForm" :rules="commentRules" ref="commentFormRef">
        <el-form-item prop="content">
          <el-input
            v-model="commentForm.content"
            type="textarea"
            placeholder="请输入评论内容"
            rows="4"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCommentDialog = false">取消</el-button>
          <el-button type="primary" @click="submitComment" :loading="commentLoading">提交</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Star, StarFilled } from '@element-plus/icons-vue'
import api from '../services/api'

const route = useRoute()
const loading = ref(true)
const likeLoading = ref(false)
const commentLoading = ref(false)
const showCommentDialog = ref(false)
const article = ref({})
const comments = ref([])
const commentPage = ref(1)
const commentPageSize = ref(20)
const totalComments = ref(0)

const commentForm = ref({
  content: ''
})

const commentRules = {
  content: [
    { required: true, message: '请输入评论内容', trigger: 'blur' },
    { min: 5, message: '评论内容不能少于5个字符', trigger: 'blur' }
  ]
}

const commentFormRef = ref(null)

const fetchArticleDetail = async () => {
  try {
    loading.value = true
    const response = await api.get(`/api/articles/${route.params.id}`, {
      params: {
        page: commentPage.value,
        per_page: commentPageSize.value
      }
    })
    article.value = response.data
    comments.value = response.data.comments
    totalComments.value = response.data.pagination.total_items
  } catch (error) {
    ElMessage.error('获取文章详情失败')
  } finally {
    loading.value = false
  }
}

const toggleLike = async () => {
  try {
    likeLoading.value = true
    if (article.value.is_liked) {
      await api.delete(`/api/articles/${article.value.id}/likes`)
      article.value.like_count--
      article.value.is_liked = false
      ElMessage.success('取消点赞成功')
    } else {
      await api.post(`/api/articles/${article.value.id}/likes`)
      article.value.like_count++
      article.value.is_liked = true
      ElMessage.success('点赞成功')
    }
  } catch (error) {
    ElMessage.error('操作失败')
  } finally {
    likeLoading.value = false
  }
}

const submitComment = async () => {
  try {
    await commentFormRef.value.validate()
    commentLoading.value = true
    await api.post(`/api/articles/${article.value.id}/comments`, {
      content: commentForm.value.content
    })
    ElMessage.success('评论成功')
    showCommentDialog.value = false
    commentForm.value.content = ''
    fetchArticleDetail()
  } catch (error) {
    ElMessage.error('评论失败')
  } finally {
    commentLoading.value = false
  }
}

const handleCommentSizeChange = (size) => {
  commentPageSize.value = size
  commentPage.value = 1
  fetchArticleDetail()
}

const handleCommentCurrentChange = (page) => {
  commentPage.value = page
  fetchArticleDetail()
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

watch(() => route.params.id, () => {
  fetchArticleDetail()
})

onMounted(() => {
  fetchArticleDetail()
})
</script>

<style scoped>
.article-detail-container {
  max-width: 800px;
  margin: 0 auto;
}

.article-card,
.comments-card {
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.article-header {
  margin-bottom: 20px;
}

.article-title {
  margin: 0 0 10px 0;
  font-size: 24px;
  color: #303133;
}

.article-meta {
  display: flex;
  gap: 20px;
  font-size: 14px;
  color: #909399;
}

.article-content {
  margin: 20px 0;
  line-height: 1.8;
  color: #606266;
  white-space: pre-wrap;
}

.article-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  color: #409eff;
}

.empty-comments {
  padding: 40px;
  text-align: center;
}

.comments-list {
  margin-top: 20px;
}

.comment-item {
  margin-bottom: 15px;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  font-size: 14px;
}

.comment-author {
  font-weight: bold;
  color: #303133;
}

.comment-date {
  color: #909399;
}

.comment-content {
  line-height: 1.6;
  color: #606266;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>