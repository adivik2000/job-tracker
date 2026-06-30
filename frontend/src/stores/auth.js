import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const token = ref(localStorage.getItem('token') || null)

  const isAuthenticated = computed(() => token.value !== null)

  async function login(email, password) {
    const { data } = await api.post('/apilogin', { email, password })
    user.value = data.user
    token.value = data.access_token
    localStorage.setItem('user', JSON.stringify(data.user))
    localStorage.setItem('token', data.access_token)
    router.push('/dashboard')
  }

  async function register(email, password, username) {
    const { data } = await api.post('/apiregister', { email, password, username })
    user.value = data.user
    token.value = data.access_token
    localStorage.setItem('user', JSON.stringify(data.user))
    localStorage.setItem('token', data.access_token)
    router.push('/dashboard')
  }

  function logout() {
    user.value = null
    token.value = null
    localStorage.removeItem('user')
    localStorage.removeItem('token')
    router.push('/login')
  }

  return { user, token, isAuthenticated, login, register, logout }
})
