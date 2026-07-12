<template>
  <div class="container py-4">
    <div class="page-header">
      <h2>Edit Profile</h2>
    </div>

    <div v-if="message" class="alert" :class="messageError ? 'alert-danger' : 'alert-success'">{{ message }}</div>

    <div class="card">
      <div class="card-body">
        <form @submit.prevent="saveProfile">
          <!-- Common Fields -->
          <div class="mb-3">
            <label class="form-label">Email</label>
            <input type="email" class="form-control" v-model="formData.email">
          </div>

          <!-- Student Fields -->
          <template v-if="role === 'student'">
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">Full Name</label>
                <input type="text" class="form-control" v-model="formData.full_name">
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label">Roll Number</label>
                <input type="text" class="form-control" v-model="formData.roll_number">
              </div>
            </div>
            <div class="row">
              <div class="col-md-4 mb-3">
                <label class="form-label">Branch</label>
                <select class="form-select" v-model="formData.branch">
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
                <input type="number" class="form-control" v-model="formData.year">
              </div>
              <div class="col-md-4 mb-3">
                <label class="form-label">CGPA</label>
                <input type="number" step="0.1" class="form-control" v-model="formData.cgpa" min="0" max="10">
              </div>
            </div>
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">Phone</label>
                <input type="text" class="form-control" v-model="formData.phone">
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label">Skills</label>
                <input type="text" class="form-control" v-model="formData.skills" placeholder="Python, Java, React, SQL">
              </div>
            </div>

            <!-- Resume Upload Section -->
            <div class="card bg-light mb-3">
              <div class="card-body">
                <h6 class="card-title">Resume (PDF)</h6>
                <div v-if="formData.resume_url" class="mb-2">
                  <span class="text-success">Current resume:</span>
                  <a :href="'http://localhost:5000' + formData.resume_url" target="_blank" class="ms-2 btn btn-sm btn-outline-primary">
                    View Resume
                  </a>
                </div>
                <div v-else class="mb-2 text-muted">No resume uploaded yet.</div>
                <div class="input-group">
                  <input type="file" class="form-control" accept=".pdf" @change="onResumeSelected" ref="resumeInput">
                  <button type="button" class="btn btn-primary" @click="uploadResume" :disabled="!selectedResume || uploading">
                    <span v-if="uploading" class="spinner-border spinner-border-sm me-1"></span>
                    Upload PDF
                  </button>
                </div>
                <small class="text-muted">Max 5MB. Only PDF files accepted.</small>
              </div>
            </div>
          </template>

          <!-- Company Fields -->
          <template v-if="role === 'company'">
            <div class="mb-3">
              <label class="form-label">Company Name</label>
              <input type="text" class="form-control" v-model="formData.company_name">
            </div>
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">Industry</label>
                <input type="text" class="form-control" v-model="formData.industry">
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label">Website</label>
                <input type="url" class="form-control" v-model="formData.website">
              </div>
            </div>
            <div class="row">
              <div class="col-md-6 mb-3">
                <label class="form-label">HR Contact</label>
                <input type="text" class="form-control" v-model="formData.hr_contact">
              </div>
              <div class="col-md-6 mb-3">
                <label class="form-label">HR Email</label>
                <input type="email" class="form-control" v-model="formData.hr_email">
              </div>
            </div>
            <div class="mb-3">
              <label class="form-label">Description</label>
              <textarea class="form-control" v-model="formData.description" rows="3"></textarea>
            </div>
            <div class="mb-3">
              <label class="form-label">Address</label>
              <input type="text" class="form-control" v-model="formData.address">
            </div>
          </template>

          <button type="submit" class="btn btn-primary" :disabled="saving">
            <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
            Save Changes
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api.js'
import { getRole, getUser, getProfile, updateProfile } from '../store.js'

export default {
  name: 'Profile',
  data() {
    return {
      role: getRole(),
      formData: {},
      message: '',
      messageError: false,
      saving: false,
      selectedResume: null,
      uploading: false
    }
  },
  created() {
    this.loadProfile()
  },
  methods: {
    async loadProfile() {
      try {
        const endpoint = this.role === 'student' ? '/student/profile' : '/company/profile'
        const res = await api.get(endpoint)
        this.formData = { ...res.data.profile, email: res.data.user.email }
      } catch (err) { console.error(err) }
    },
    async saveProfile() {
      this.saving = true
      this.message = ''
      try {
        const endpoint = this.role === 'student' ? '/student/profile' : '/company/profile'
        const res = await api.put(endpoint, this.formData)
        updateProfile(res.data.profile)
        this.message = 'Profile updated successfully!'
        this.messageError = false
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed to update profile'
        this.messageError = true
      }
      this.saving = false
    },
    onResumeSelected(event) {
      const file = event.target.files[0]
      if (file && file.type === 'application/pdf') {
        this.selectedResume = file
      } else if (file) {
        this.message = 'Please select a PDF file only.'
        this.messageError = true
        this.selectedResume = null
        this.$refs.resumeInput.value = ''
      }
    },
    async uploadResume() {
      if (!this.selectedResume) return
      this.uploading = true
      this.message = ''
      try {
        const formData = new FormData()
        formData.append('resume', this.selectedResume)
        const res = await api.post('/student/resume', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        this.formData.resume_url = res.data.resume_url
        updateProfile(res.data.profile)
        this.message = 'Resume uploaded successfully!'
        this.messageError = false
        this.selectedResume = null
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed to upload resume'
        this.messageError = true
      }
      this.uploading = false
    }
  }
}
</script>
