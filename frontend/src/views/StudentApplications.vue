<template>
  <div class="container py-4">
    <div class="page-header d-flex justify-content-between align-items-center">
      <h2>📋 Student Application History</h2>
      <div>
        <button class="btn btn-outline-primary btn-sm me-2" @click="exportCSV">📥 Export CSV</button>
        <button class="btn btn-outline-secondary btn-sm" @click="exportAsync">📧 Email Export</button>
      </div>
    </div>

    <div v-if="message" class="alert" :class="messageError ? 'alert-danger' : 'alert-info'">{{ message }}</div>

    <!-- Student Info -->
    <div class="card mb-4" v-if="student">
      <div class="card-body">
        <p class="mb-1"><strong>Student Name:</strong> {{ student.full_name }}</p>
        <p class="mb-0"><strong>Department:</strong> {{ student.branch }}</p>
      </div>
    </div>

    <!-- Applications Table -->
    <div class="card">
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>Drive No</th>
                <th>Job Title</th>
                <th>Company</th>
                <th>Date</th>
                <th>Status</th>
                <th>Details / Remarks</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(a, idx) in applications" :key="a.id">
                <td>{{ idx + 1 }}</td>
                <td>{{ a.job_title }}</td>
                <td>{{ a.company_name }}</td>
                <td>{{ formatDate(a.application_date) }}</td>
                <td><span :class="statusBadgeClass(a.status)">{{ formatStatus(a.status) }}</span></td>
                <td>
                  <div v-if="a.status === 'interview_scheduled'">
                    <strong>Interview:</strong> {{ formatDateTime(a.interview_date) }}<br>
                    <small>Mode: {{ a.interview_mode }}</small><br>
                    <small v-if="a.interview_link">Link: <a :href="a.interview_link" target="_blank">{{ a.interview_link }}</a></small>
                    <div v-if="a.remarks" class="mt-1"><small>Notes: {{ a.remarks }}</small></div>
                  </div>
                  <div v-else>
                    {{ a.remarks || '-' }}
                  </div>
                </td>
              </tr>
              <tr v-if="!applications.length"><td colspan="6" class="text-center text-muted">No applications yet</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Placement History -->
    <div class="card mt-4" v-if="placements.length">
      <div class="card-header bg-success text-white"><h5 class="mb-0">🎉 Placement History</h5></div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table">
            <thead>
              <tr><th>Company</th><th>Position</th><th>Package</th><th>Offer Date</th></tr>
            </thead>
            <tbody>
              <tr v-for="p in placements" :key="p.id">
                <td>{{ p.company_name }}</td>
                <td>{{ p.job_title }}</td>
                <td>{{ p.salary_package || '-' }}</td>
                <td>{{ formatDate(p.offer_date) }}</td>
              </tr>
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
  name: 'StudentApplications',
  data() {
    return {
      student: null,
      applications: [],
      placements: [],
      message: '',
      messageError: false
    }
  },
  created() {
    this.loadData()
  },
  methods: {
    async loadData() {
      try {
        // Load profile
        const profileRes = await api.get('/student/profile')
        this.student = profileRes.data.profile

        // Load applications
        const appRes = await api.get('/student/applications')
        this.applications = appRes.data

        // Load placement history
        const histRes = await api.get('/student/history')
        this.placements = histRes.data
      } catch (err) { console.error(err) }
    },
    async exportCSV() {
      try {
        const res = await api.get('/export/csv', { responseType: 'blob' })
        const url = window.URL.createObjectURL(new Blob([res.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', 'applications.csv')
        document.body.appendChild(link)
        link.click()
        link.remove()
        this.message = 'CSV downloaded!'
        this.messageError = false
      } catch (err) {
        this.message = 'Failed to export'
        this.messageError = true
      }
    },
    async exportAsync() {
      try {
        const res = await api.post('/export/csv/async')
        this.message = res.data.message
        this.messageError = false
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed'
        this.messageError = true
      }
    },
    formatDate(dateStr) {
      if (!dateStr) return '-'
      return new Date(dateStr).toLocaleDateString('en-IN')
    },
    formatDateTime(dateStr) {
      if (!dateStr) return '-'
      return new Date(dateStr).toLocaleString('en-IN', {
        day: 'numeric', month: 'short', year: 'numeric',
        hour: '2-digit', minute: '2-digit'
      })
    },
    statusBadgeClass(status) {
      const map = {
        applied: 'badge badge-applied',
        interview_scheduled: 'badge badge-interview_scheduled',
        shortlisted: 'badge badge-shortlisted',
        selected: 'badge badge-selected',
        rejected: 'badge badge-rejected'
      }
      return map[status] || 'badge bg-secondary'
    },
    formatStatus(status) {
      if (!status) return ''
      return status.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())
    }
  }
}
</script>
