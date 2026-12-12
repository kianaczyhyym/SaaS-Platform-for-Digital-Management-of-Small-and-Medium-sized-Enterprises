import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import axios from 'axios'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(ElementPlus)

// 全局挂载 axios，供组件内使用 this.$axios
app.config.globalProperties.$axios = axios

// 请求拦截器：自动在请求头中加上 token
axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

// 响应拦截器：自动刷新 token
axios.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const res = await axios.post('/api/token/refresh/', {
            refresh: refreshToken,
          })
          const newAccessToken = res.data.access
          localStorage.setItem('token', newAccessToken)
          originalRequest.headers['Authorization'] = `Bearer ${newAccessToken}`
          return axios(originalRequest)
        } catch (refreshError) {
          // refresh token 也过期，跳转登录
          localStorage.clear()
          window.location.href = '/'
          return Promise.reject(refreshError)
        }
      }
    }
    return Promise.reject(error)
  },
)
axios.defaults.baseURL = ''
app.mount('#app')
