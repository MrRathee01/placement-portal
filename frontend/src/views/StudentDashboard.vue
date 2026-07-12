<template>
  <div class="container-fluid py-4">
    <!-- Welcome Banner -->
    <div class="welcome-banner d-flex justify-content-between align-items-center">
      <div>
        <h2>Welcome, {{ student?.full_name || 'Student' }} 👋</h2>
        <p class="mb-0">{{ student?.branch }} | CGPA: {{ student?.cgpa || '-' }}</p>
      </div>
      <div>
        <router-link to="/profile" class="btn btn-light btn-sm me-2">✏️ Edit Profile</router-link>
        <router-link to="/student/applications" class="btn btn-light btn-sm">📋 History</router-link>
      </div>
    </div>

    <!-- Stats -->
    <div class="row mb-4">
      <div class="col-md-4 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #4361ee, #3a56d4);">
          <div class="stat-number">{{ drives.length }}</div>
          <div class="stat-label">Available Drives</div>
        </div>
      </div>
      <div class="col-md-4 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #06d6a0, #05b384);">
          <div class="stat-number">{{ totalApplications }}</div>
          <div class="stat-label">My Applications</div>
        </div>
      </div>
      <div class="col-md-4 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #7209b7, #560bad);">
          <div class="stat-number">{{ totalPlacements }}</div>
          <div class="stat-label">Placements</div>
        </div>
      </div>
    </div>

    <!-- Search/Filter -->
    <div class="card mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Approved Placement Drives</h5>
        <div class="d-flex gap-2">
          <input type="text" class="form-control form-control-sm" v-model="searchQuery" placeholder="Search drives..." @input="filterDrives" style="width: 200px;">
          <button class="btn btn-sm btn-outline-primary" @click="exportCSV">📥 Export CSV</button>
        </div>
      </div>
      <div class="card-body">
        <div v-if="exportMsg" class="alert alert-info">{{ exportMsg }}</div>
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Sr No</th><th>Drive Name</th><th>Company</th><th>Deadline</th><th>Package</th><th>Eligible</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-for="(d, idx) in filteredDrives" :key="d.id">
                <td>{{ idx + 1 }}</td>
                <td>{{ d.job_title }}</td>
                <td>{{ d.company_name }}</td>
                <td>{{ formatDate(d.application_deadline) }}</td>
                <td>{{ d.salary_package || '-' }}</td>
                <td>
                  <span v-if="d.is_eligible" class="badge bg-success">✓</span>
                  <span v-else class="badge bg-secondary">✗</span>
                </td>
                <td>
                  <router-link :to="'/drive/' + d.id" class="btn btn-sm btn-info me-1">View Details</router-link>
                  <button v-if="!d.already_applied && d.is_eligible" class="btn btn-sm btn-success" @click="applyForDrive(d.id)">Apply</button>
                  <span v-if="d.already_applied" :class="'badge badge-' + d.application_status">{{ d.application_status }}</span>
                </td>
              </tr>
              <tr v-if="!filteredDrives.length"><td colspan="7" class="text-center text-muted">No drives found</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Applied Drives -->
    <div class="card mb-4">
      <div class="card-header"><h5 class="mb-0">Applied Drives</h5></div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Sr No</th><th>Drive Name</th><th>Company</th><th>Date</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-for="(d, idx) in appliedDrives" :key="d.id">
                <td>{{ idx + 1 }}</td>
                <td>{{ d.job_title }}</td>
                <td>{{ d.company_name }}</td>
                <td>{{ formatDate(d.application_deadline) }}</td>
                <td><span :class="'badge badge-' + d.application_status">{{ d.application_status }}</span></td>
                <td><router-link :to="'/drive/' + d.id" class="btn btn-sm btn-info">View Details</router-link></td>
              </tr>
              <tr v-if="!appliedDrives.length"><td colspan="6" class="text-center text-muted">No applications yet</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api.js'

export default {
  name: 'StudentDashboard',
  data() {
    return {
      student: null,
      drives: [],
      searchQuery: '',
      totalApplications: 0,
      totalPlacements: 0,
      exportMsg: ''
    }
  },
  computed: {
    filteredDrives() {
      if (!this.searchQuery) return this.drives
      const q = this.searchQuery.toLowerCase()
      return this.drives.filter(d =>
        d.job_title.toLowerCase().includes(q) ||
        (d.company_name && d.company_name.toLowerCase().includes(q))
      )
    },
    appliedDrives() {
      return this.drives.filter(d => d.already_applied)
    }
  },
  created() {
    this.loadDashboard()
  },
  methods: {
    async loadDashboard() {
      try {
        const res = await api.get('/student/dashboard')
        this.student = res.data.student
        this.totalApplications = res.data.total_applications
        this.totalPlacements = res.data.total_placements
        
        // Load drives with eligibility info
        const drivesRes = await api.get('/student/drives')
        this.drives = drivesRes.data
      } catch (err) { console.error(err) }
    },
    async applyForDrive(driveId) {
      try {
        await api.post(`/student/drives/${driveId}/apply`)
        alert('Application submitted successfully!')
        this.loadDashboard()
      } catch (err) {
        alert(err.response?.data?.error || 'Failed to apply')
      }
    },
    async exportCSV() {
      try {
        const res = await api.get('/export/csv', { responseType: 'blob' })
        // Download the file
        const url = window.URL.createObjectURL(new Blob([res.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', 'applications.csv')
        document.body.appendChild(link)
        link.click()
        link.remove()
        this.exportMsg = 'CSV downloaded successfully!'
      } catch (err) {
        this.exportMsg = 'Failed to export CSV'
      }
    },
    filterDrives() { /* computed handles it */ },
    formatDate(dateStr) {
      if (!dateStr) return '-'
      return new Date(dateStr).toLocaleDateString('en-IN')
    }
  }
}
</script>
