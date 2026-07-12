<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="text-center mb-4">
        <h2>🎓 Placement Portal</h2>
        <p class="text-muted">Login to your account</p>
      </div>

      <div v-if="error" class="alert alert-danger">{{ error }}</div>

      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label for="username" class="form-label">Username</label>
          <input type="text" class="form-control" id="username" v-model="username" required placeholder="Enter username">
        </div>

        <div class="mb-3">
          <label for="password" class="form-label">Password</label>
          <input type="password" class="form-control" id="password" v-model="password" required placeholder="Enter password">
        </div>

        <button type="submit" class="btn btn-primary w-100 py-2" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Login
        </button>
      </form>

      <p class="text-center mt-3 mb-0">
        Don't have an account?
        <router-link to="/register" class="text-decoration-none">Register</router-link>
      </p>
    </div>
  </div>
</template>

<script>
import api from '../api.js'
import { setAuth } from '../store.js'

export default {
  name: 'Login',
  data() {
    return {
      username: '',
      password: '',
      error: '',
      loading: false
    }
  },
  methods: {
    async handleLogin() {
      this.error = ''
      this.loading = true

      try {
        const res = await api.post('/auth/login', {
          username: this.username,
          password: this.password
        })

        setAuth(res.data.token, res.data.user, res.data.profile)

        // Redirect based on role
        const role = res.data.user.role
        if (role === 'admin') this.$router.push('/admin/dashboard')
        else if (role === 'company') this.$router.push('/company/dashboard')
        else if (role === 'student') this.$router.push('/student/dashboard')
      } catch (err) {
        this.error = err.response?.data?.error || 'Login failed. Please try again.'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
