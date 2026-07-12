<template>
  <div class="container-fluid py-4">
    <!-- Welcome Banner -->
    <div class="welcome-banner">
      <h2>Welcome, Admin 👋</h2>
      <p class="mb-0">Manage placement activities from your dashboard</p>
    </div>

    <!-- Search Bar -->
    <div class="row mb-4">
      <div class="col-md-6">
        <div class="input-group">
          <select class="form-select" style="max-width: 160px;" v-model="searchType">
            <option value="all">All</option>
            <option value="students">Students</option>
            <option value="companies">Companies</option>
          </select>
          <input type="text" class="form-control" v-model="searchQuery" placeholder="Search students or companies..." @keyup.enter="doSearch">
          <button class="btn btn-primary" @click="doSearch">🔍 Search</button>
        </div>
      </div>
    </div>

    <!-- Search Results -->
    <div v-if="searchResults" class="card mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Search Results</h5>
        <button class="btn btn-sm btn-outline-secondary" @click="searchResults = null">✕ Close</button>
      </div>
      <div class="card-body">
        <div v-if="searchResults.students && searchResults.students.length">
          <h6>Students</h6>
          <ul class="list-group mb-3">
            <li class="list-group-item" v-for="s in searchResults.students" :key="s.id">
              {{ s.full_name }} — {{ s.branch }} — CGPA: {{ s.cgpa }}
            </li>
          </ul>
        </div>
        <div v-if="searchResults.companies && searchResults.companies.length">
          <h6>Companies</h6>
          <ul class="list-group">
            <li class="list-group-item" v-for="c in searchResults.companies" :key="c.id">
              {{ c.company_name }} — {{ c.industry }} —
              <span :class="'badge badge-' + c.approval_status">{{ c.approval_status }}</span>
            </li>
          </ul>
        </div>
        <div v-if="(!searchResults.students || !searchResults.students.length) && (!searchResults.companies || !searchResults.companies.length)">
          <p class="text-muted mb-0">No results found.</p>
        </div>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="row mb-4">
      <div class="col-md-3 col-sm-6 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #4361ee, #3a56d4);">
          <div class="stat-number">{{ stats.total_students || 0 }}</div>
          <div class="stat-label">Total Students</div>
        </div>
      </div>
      <div class="col-md-3 col-sm-6 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #7209b7, #560bad);">
          <div class="stat-number">{{ stats.total_companies || 0 }}</div>
          <div class="stat-label">Total Companies</div>
        </div>
      </div>
      <div class="col-md-3 col-sm-6 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #06d6a0, #05b384);">
          <div class="stat-number">{{ stats.total_drives || 0 }}</div>
          <div class="stat-label">Total Drives</div>
        </div>
      </div>
      <div class="col-md-3 col-sm-6 mb-3">
        <div class="stat-card" style="background: linear-gradient(135deg, #118ab2, #0e7490);">
          <div class="stat-number">{{ stats.total_placements || 0 }}</div>
          <div class="stat-label">Total Placements</div>
        </div>
      </div>
    </div>

    <!-- Registered Companies -->
    <div class="card mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Registered Companies</h5>
        <div>
          <select class="form-select form-select-sm" v-model="companyFilter" @change="loadCompanies" style="width: auto; display: inline-block;">
            <option value="">All</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
      </div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Company Name</th><th>Industry</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-for="c in companies" :key="c.id">
                <td>{{ c.company_name }}</td>
                <td>{{ c.industry || '-' }}</td>
                <td><span :class="'badge badge-' + c.approval_status">{{ c.approval_status }}</span></td>
                <td>
                  <button v-if="c.approval_status === 'pending'" class="btn btn-sm btn-success me-1" @click="approveCompany(c.id, 'approved')">Approve</button>
                  <button v-if="c.approval_status === 'pending'" class="btn btn-sm btn-danger me-1" @click="approveCompany(c.id, 'rejected')">Reject</button>
                  <button class="btn btn-sm" :class="c.is_blacklisted ? 'btn-warning' : 'btn-outline-danger'" @click="toggleBlacklist(c.user_id, 'company', !c.is_blacklisted)">
                    {{ c.is_blacklisted ? 'Unblacklist' : 'Blacklist' }}
                  </button>
                </td>
              </tr>
              <tr v-if="!companies.length"><td colspan="4" class="text-center text-muted">No companies found</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Registered Students -->
    <div class="card mb-4">
      <div class="card-header"><h5 class="mb-0">Registered Students</h5></div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Name</th><th>Roll No</th><th>Branch</th><th>CGPA</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-for="s in students" :key="s.id">
                <td>{{ s.full_name }}</td>
                <td>{{ s.roll_number || '-' }}</td>
                <td>{{ s.branch || '-' }}</td>
                <td>{{ s.cgpa || '-' }}</td>
                <td>
                  <button class="btn btn-sm" :class="s.is_blacklisted ? 'btn-warning' : 'btn-outline-danger'" @click="toggleBlacklist(s.user_id, 'student', !s.is_blacklisted)">
                    {{ s.is_blacklisted ? 'Unblacklist' : 'Blacklist' }}
                  </button>
                </td>
              </tr>
              <tr v-if="!students.length"><td colspan="5" class="text-center text-muted">No students found</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Placement Drives -->
    <div class="card mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Placement Drives</h5>
        <select class="form-select form-select-sm" v-model="driveFilter" @change="loadDrives" style="width: auto;">
          <option value="">All</option>
          <option value="pending">Pending</option>
          <option value="approved">Approved</option>
          <option value="closed">Closed</option>
        </select>
      </div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Sr No</th><th>Drive Name</th><th>Company</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-for="(d, idx) in drives" :key="d.id">
                <td>{{ idx + 1 }}</td>
                <td>{{ d.job_title }}</td>
                <td>{{ d.company_name }}</td>
                <td><span :class="'badge badge-' + d.status">{{ d.status }}</span></td>
                <td>
                  <router-link :to="'/drive/' + d.id" class="btn btn-sm btn-info me-1">View Details</router-link>
                  <button v-if="d.status === 'pending'" class="btn btn-sm btn-success me-1" @click="approveDrive(d.id, 'approved')">Approve</button>
                  <button v-if="d.status === 'pending'" class="btn btn-sm btn-danger me-1" @click="approveDrive(d.id, 'rejected')">Reject</button>
                  <button v-if="d.status === 'approved'" class="btn btn-sm btn-secondary" @click="approveDrive(d.id, 'closed')">Close</button>
                </td>
              </tr>
              <tr v-if="!drives.length"><td colspan="5" class="text-center text-muted">No drives found</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Student Applications -->
    <div class="card mb-4">
      <div class="card-header"><h5 class="mb-0">Student Applications</h5></div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Sr No</th><th>Student</th><th>Drive</th><th>Company</th><th>Date</th><th>Status</th></tr>
            </thead>
            <tbody>
              <tr v-for="(a, idx) in applications" :key="a.id">
                <td>{{ idx + 1 }}</td>
                <td>{{ a.student_name }}</td>
                <td>{{ a.job_title }}</td>
                <td>{{ a.company_name }}</td>
                <td>{{ formatDate(a.application_date) }}</td>
                <td><span :class="'badge badge-' + a.status">{{ a.status }}</span></td>
              </tr>
              <tr v-if="!applications.length"><td colspan="6" class="text-center text-muted">No applications found</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Celery Trigger Buttons (for Viva Demo) -->
    <div class="card mb-4">
      <div class="card-header"><h5 class="mb-0">⚙️ Background Jobs (Viva Demo)</h5></div>
      <div class="card-body">
        <div v-if="triggerMsg" class="alert" :class="triggerError ? 'alert-danger' : 'alert-success'">{{ triggerMsg }}</div>
        <button class="btn btn-outline-primary me-2" @click="triggerReminders" :disabled="triggering">
          📧 Trigger Daily Reminders
        </button>
        <button class="btn btn-outline-primary" @click="triggerReports" :disabled="triggering">
          📊 Trigger Monthly Report
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api.js'

export default {
  name: 'AdminDashboard',
  data() {
    return {
      stats: {},
      companies: [],
      students: [],
      drives: [],
      applications: [],
      companyFilter: '',
      driveFilter: '',
      searchQuery: '',
      searchType: 'all',
      searchResults: null,
      triggerMsg: '',
      triggerError: false,
      triggering: false
    }
  },
  created() {
    this.loadDashboard()
    this.loadCompanies()
    this.loadStudents()
    this.loadDrives()
    this.loadApplications()
  },
  methods: {
    async loadDashboard() {
      try {
        const res = await api.get('/admin/dashboard')
        this.stats = res.data
      } catch (err) { console.error(err) }
    },
    async loadCompanies() {
      try {
        const params = this.companyFilter ? { status: this.companyFilter } : {}
        const res = await api.get('/admin/companies', { params })
        this.companies = res.data
      } catch (err) { console.error(err) }
    },
    async loadStudents() {
      try {
        const res = await api.get('/admin/students')
        this.students = res.data
      } catch (err) { console.error(err) }
    },
    async loadDrives() {
      try {
        const params = this.driveFilter ? { status: this.driveFilter } : {}
        const res = await api.get('/admin/drives', { params })
        this.drives = res.data
      } catch (err) { console.error(err) }
    },
    async loadApplications() {
      try {
        const res = await api.get('/admin/applications')
        this.applications = res.data
      } catch (err) { console.error(err) }
    },
    async approveCompany(id, status) {
      try {
        await api.put(`/admin/companies/${id}/approve`, { status })
        this.loadCompanies()
        this.loadDashboard()
      } catch (err) { alert(err.response?.data?.error || 'Failed') }
    },
    async approveDrive(id, status) {
      try {
        await api.put(`/admin/drives/${id}/approve`, { status })
        this.loadDrives()
        this.loadDashboard()
      } catch (err) { alert(err.response?.data?.error || 'Failed') }
    },
    async toggleBlacklist(userId, type, blacklist) {
      try {
        await api.put(`/admin/users/${userId}/toggle-active`, {
          is_blacklisted: blacklist,
          is_active: !blacklist
        })
        if (type === 'company') this.loadCompanies()
        else this.loadStudents()
        this.loadDashboard()
      } catch (err) { alert(err.response?.data?.error || 'Failed') }
    },
    async doSearch() {
      if (!this.searchQuery.trim()) return
      try {
        const res = await api.get('/admin/search', {
          params: { q: this.searchQuery, type: this.searchType }
        })
        this.searchResults = res.data
      } catch (err) { console.error(err) }
    },
    async triggerReminders() {
      this.triggering = true
      try {
        const res = await api.post('/admin/trigger-reminders')
        this.triggerMsg = res.data.message
        this.triggerError = false
      } catch (err) {
        this.triggerMsg = err.response?.data?.error || 'Failed'
        this.triggerError = true
      }
      this.triggering = false
    },
    async triggerReports() {
      this.triggering = true
      try {
        const res = await api.post('/admin/trigger-reports')
        this.triggerMsg = res.data.message
        this.triggerError = false
      } catch (err) {
        this.triggerMsg = err.response?.data?.error || 'Failed'
        this.triggerError = true
      }
      this.triggering = false
    },
    formatDate(dateStr) {
      if (!dateStr) return '-'
      return new Date(dateStr).toLocaleDateString('en-IN')
    }
  }
}
</script>
