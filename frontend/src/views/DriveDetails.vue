<template>
  <div class="container py-4">
    <button class="btn btn-outline-secondary mb-3" @click="$router.back()">← Go Back</button>
    
    <div v-if="drive" class="card">
      <div class="card-body">
        <div class="row">
          <div class="col-md-8">
            <h3>{{ drive.job_title }}</h3>
            <p class="text-muted mb-2">
              <strong>Company:</strong> {{ drive.company_name }}
              <span :class="'badge badge-' + drive.status + ' ms-2'">{{ drive.status }}</span>
            </p>
            
            <hr>
            
            <h5>Job Description</h5>
            <p>{{ drive.job_description || 'No description provided.' }}</p>
            
            <div class="row mt-3">
              <div class="col-md-6 mb-2">
                <strong>💰 Salary:</strong> {{ drive.salary_package || 'Not disclosed' }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>📍 Location:</strong> {{ drive.location || 'Not specified' }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>🎓 Branch:</strong> {{ drive.eligibility_branch || 'All' }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>📊 Min CGPA:</strong> {{ drive.eligibility_cgpa || 'None' }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>📅 Batch Year:</strong> {{ drive.eligibility_year || 'Any' }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>⏰ Deadline:</strong> {{ formatDate(drive.application_deadline) }}
              </div>
            </div>
          </div>
          <div class="col-md-4 text-center d-flex flex-column justify-content-center align-items-center">
            <div class="bg-light rounded p-4 mb-3" style="width: 150px; height: 150px; display: flex; align-items: center; justify-content: center;">
              <span style="font-size: 4rem;">🏢</span>
            </div>
            <h5>{{ drive.company_name }}</h5>
            <!-- Apply button for students -->
            <button v-if="role === 'student' && drive.status === 'approved'" class="btn btn-success mt-2" @click="applyForDrive" :disabled="applied">
              {{ applied ? 'Already Applied' : 'Apply Now' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
      <p class="mt-2">Loading drive details...</p>
    </div>
  </div>
</template>

<script>
import api from '../api.js'
import { getRole } from '../store.js'

export default {
  name: 'DriveDetails',
  data() {
    return {
      drive: null,
      role: getRole(),
      applied: false
    }
  },
  created() {
    this.loadDrive()
  },
  methods: {
    async loadDrive() {
      const id = this.$route.params.id
      try {
        // Try student endpoint first (has eligibility info)
        if (this.role === 'student') {
          const res = await api.get('/student/drives')
          const drive = res.data.find(d => d.id == id)
          if (drive) {
            this.drive = drive
            this.applied = drive.already_applied
            return
          }
        }
        // Fallback: admin or company views
        if (this.role === 'admin') {
          const res = await api.get('/admin/drives')
          this.drive = res.data.find(d => d.id == id)
        } else if (this.role === 'company') {
          const res = await api.get('/company/drives')
          this.drive = res.data.find(d => d.id == id)
        }
      } catch (err) { console.error(err) }
    },
    async applyForDrive() {
      try {
        await api.post(`/student/drives/${this.drive.id}/apply`)
        alert('Application submitted successfully!')
        this.applied = true
      } catch (err) {
        alert(err.response?.data?.error || 'Failed to apply')
      }
    },
    formatDate(dateStr) {
      if (!dateStr) return 'No deadline'
      return new Date(dateStr).toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' })
    }
  }
}
</script>
