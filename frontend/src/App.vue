<template>
  <div class="app-container">
    <el-container>
      <el-header v-if="$route.name !== 'login' && $route.name !== 'register'">
        <div class="header-content">
          <h1 class="logo">Flask Blog</h1>
          <el-menu :default-active="activeIndex" class="el-menu-demo" mode="horizontal" @select="handleSelect">
            <el-menu-item index="/">首页</el-menu-item>
            <el-menu-item index="/create" v-if="isLoggedIn">写文章</el-menu-item>
            <el-menu-item index="/profile" v-if="isLoggedIn">{{ user?.username }}</el-menu-item>
            <el-menu-item index="/login" v-if="!isLoggedIn">登录</el-menu-item>
            <el-menu-item index="/register" v-if="!isLoggedIn">注册</el-menu-item>
            <el-menu-item index="/logout" v-if="isLoggedIn">退出</el-menu-item>
          </el-menu>
        </div>
      </el-header>
      <el-main>
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
      <el-footer>
        <p>© 2026 Flask Blog. All rights reserved.</p>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './store/auth'

const router = useRouter()
const authStore = useAuthStore()

const activeIndex = computed(() => {
  return router.currentRoute.value.path
})

const isLoggedIn = computed(() => {
  return authStore.isLoggedIn
})

const user = computed(() => {
  return authStore.user
})

const handleSelect = (key) => {
  if (key === '/logout') {
    authStore.logout()
    router.push('/login')
  } else {
    router.push(key)
  }
}

onMounted(() => {
  authStore.checkAuth()
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 60px;
}

.logo {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
  margin: 0;
}

.el-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 0;
}

.el-main {
  padding: 20px;
  min-height: 600px;
}

.el-footer {
  text-align: center;
  padding: 20px;
  background-color: #fff;
  box-shadow: 0 -2px 4px rgba(0, 0, 0, 0.1);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>