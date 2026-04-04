import { defineStore } from 'pinia'
import api from '../services/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token'),
    isLoggedIn: !!localStorage.getItem('token')
  }),
  
  actions: {
    async login(email, password) {
      try {
        const response = await api.post('/api/sessions', { email, password })
        this.token = response.data.access_token
        this.user = response.data.user
        this.isLoggedIn = true
        localStorage.setItem('token', this.token)
        return response.data
      } catch (error) {
        throw error.response.data
      }
    },
    
    async register(username, email, password) {
      try {
        const response = await api.post('/api/users', { username, email, password })
        return response.data
      } catch (error) {
        throw error.response.data
      }
    },
    
    async checkAuth() {
      if (!this.token) return
      
      try {
        const response = await api.get('/api/users/me')
        this.user = response.data
        this.isLoggedIn = true
      } catch (error) {
        this.logout()
      }
    },
    
    logout() {
      this.user = null
      this.token = null
      this.isLoggedIn = false
      localStorage.removeItem('token')
    }
  }
})