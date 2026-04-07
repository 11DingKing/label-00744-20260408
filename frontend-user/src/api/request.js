import axios from 'axios'
import toast from '@/utils/toast'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

request.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const msg = error.response?.data?.message || error.response?.data?.detail || '网络请求失败，请稍后重试'
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      router.push('/login')
      toast.warning('登录已过期，请重新登录')
    } else {
      toast.error(msg)
    }
    return Promise.reject(error)
  }
)

export default request
