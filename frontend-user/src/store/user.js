import { defineStore } from 'pinia'
import { ref } from 'vue'
import { login as loginApi, register as registerApi, getMe } from '@/api/authApi'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  async function login(username, password) {
    const res = await loginApi({ username, password })
    token.value = res.access_token
    localStorage.setItem('token', res.access_token)
    return res
  }

  async function register(username, password, nickname) {
    const res = await registerApi({ username, password, nickname })
    token.value = res.access_token
    localStorage.setItem('token', res.access_token)
    return res
  }

  async function fetchUserInfo() {
    const res = await getMe()
    userInfo.value = res
    return res
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  return { token, userInfo, login, register, fetchUserInfo, logout }
})
