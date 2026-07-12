<template>
  <div class="auth-container">
    <div class="auth-card" style="max-width: 550px;">
      <div class="text-center mb-4">
        <h2>🎓 Create Account</h2>
        <p class="text-muted">Register as a Student or Company</p>
      </div>

      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div v-if="success" class="alert alert-success">{{ success }}</div>

      <form @submit.prevent="handleRegister">
        <!-- Role Selection -->
        <div class="mb-3">
          <label class="form-label">Register as</label>
          <div class="btn-group w-100" role="group">
            <input type="radio" class="btn-check" id="role-student" v-model="role" value="student">
            <label class="btn btn-outline-primary" for="role-student">🎒 Student</label>
            <input type="radio" class="btn-check" id="role-company" v-model="role" value="company">
            <label class="btn btn-outline-primary" for="role-company">🏢 Company</label>
          </div>
        </div>

        <!-- Common Fields -->
        <div class="row">
          <div class="col-md-6 mb-3">
            <label for="username" class="form-label">Username</label>
            <input type="text" class="form-control" id="username" v-model="username" required>
          </div>
          <div class="col-md-6 mb-3">
            <label for="email" class="form-label">Email</label>
            <input type="email" class="form-control" id="email" v-model="email" required>
          </div>
        </div>

        <div class="mb-3">
          <label for="password" class="form-label">Password</label>
          <input type="password" class="form-control" id="password" v-model="password" required minlength="4">
        </div>

        <!-- Student-specific Fields -->
        <template v-if="role === 'student'">
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Full Name</label>
              <input type="text" class="form-control" v-model="full_name" required>
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Roll Number</label>
              <input type="text" class="form-control" v-model="roll_number">
            </div>
          </div>
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="form-label">Branch</label>
              <select class="form-select" v-model="branch">
                <option value="">Select</option>
                <option>Computer Science</option>
                <option>Electronics</option>
                <option>Mechanical</option>
                <option>Electrical</option>
                <option>Civil</option>
              </select>
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Year</label>
              <input type="number" class="form-control" v-model="year" min="2024" max="2030">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">CGPA</label>
              <input type="number" step="0.1" class="form-control" v-model="cgpa" min="0" max="10">
            </div>
          </div>
        </template>

        <!-- Company-specific Fields -->
        <template v-if="role === 'company'">
          <div class="mb-3">
            <label class="form-label">Company Name</label>
            <input type="text" class="form-control" v-model="company_name" required>
          </div>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Industry</label>
              <input type="text" class="form-control" v-model="industry">
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Website</label>
              <input type="url" class="form-control" v-model="website" placeholder="https://...">
            </div>
          </div>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">HR Contact Name</label>
              <input type="text" class="form-control" v-model="hr_contact">
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">HR Email</label>
              <input type="email" class="form-control" v-model="hr_email">
            </div>
          </div>
        </template>

        <button type="submit" class="btn btn-primary w-100 py-2 mt-2" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Register
        </button>
      </form>

      <p class="text-center mt-3 mb-0">
        Already have an account?
        <router-link to="/login" class="text-decoration-none">Login</router-link>
      </p>
    </div>
  </div>
</template>

<script>
import api from '../api.js'
import { setAuth } from '../store.js'

export default {
  name: 'Register',
  data() {
    return {
      role: 'student',
      username: '', email: '', password: '',
      // Student fields
      full_name: '', roll_number: '', branch: '', year: 2025, cgpa: null,
      // Company fields
      company_name: '', industry: '', website: '', hr_contact: '', hr_email: '',
      error: '', success: '', loading: false
    }
  },
  methods: {
    async handleRegister() {
      this.error = ''
      this.success = ''
      this.loading = true

      try {
        const payload = {
          username: this.username,
          email: this.email,
          password: this.password,
          role: this.role
        }

        if (this.role === 'student') {
          payload.full_name = this.full_name
          payload.roll_number = this.roll_number
          payload.branch = this.branch
          payload.year = this.year
          payload.cgpa = this.cgpa
        } else {
          payload.company_name = this.company_name
          payload.industry = this.industry
          payload.website = this.website
          payload.hr_contact = this.hr_contact
          payload.hr_email = this.hr_email || this.email
        }

        const res = await api.post('/auth/register', payload)
        setAuth(res.data.token, res.data.user, res.data.profile)

        if (this.role === 'company') {
          this.$router.push('/company/dashboard')
        } else {
          this.$router.push('/student/dashboard')
        }
      } catch (err) {
        this.error = err.response?.data?.error || 'Registration failed.'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
