<template>
  <div style="padding: 20px">
    <div style="display: flex; justify-content: space-between; align-items: center">
      <h2>中小企业数字化管理平台</h2>
      <div v-if="token">
        <el-button type="danger" size="small" @click="logout">退出登录</el-button>
      </div>
    </div>

    <!-- 未登录时显示登录表单 -->
    <div v-if="!token">
      <el-form :model="loginForm" label-width="80px" style="max-width: 400px">
        <el-form-item label="用户名">
          <el-input v-model="loginForm.username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input type="password" v-model="loginForm.password" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="login">登录</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 已登录时显示菜单和内容 -->
    <div v-else>
      <el-menu mode="horizontal" @select="handleMenuSelect">
        <el-menu-item index="/inventory">库存管理</el-menu-item>
        <el-menu-item index="/customers">客户管理</el-menu-item>
        <el-menu-item index="/finance">财务</el-menu-item>
        <el-menu-item index="/unsettled">待结算货款</el-menu-item>
      </el-menu>
      <router-view />
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      token: localStorage.getItem('token') || '',
      loginForm: { username: '', password: '' },
    }
  },
  methods: {
    async login() {
      try {
        const res = await this.$axios.post('/api/token/', this.loginForm)
        this.token = res.data.access
        // 同时保存 refresh_token，以便后续自动刷新
        localStorage.setItem('token', res.data.access)
        localStorage.setItem('refresh_token', res.data.refresh)
        this.$router.push('/inventory')
      } catch (err) {
        alert('登录失败，请检查用户名密码或后端服务')
      }
    },
    logout() {
      localStorage.removeItem('token')
      localStorage.removeItem('refresh_token')
      this.token = ''
      this.$router.push('/')
    },
    handleMenuSelect(index) {
      this.$router.push(index)
    },
  },
}
</script>
