<template>
  <div class="container-fluid py-4">
    <!-- Welcome Banner -->
    <div class="welcome-banner d-flex justify-content-between align-items-center">
      <div>
        <h2>Welcome, {{ profile?.company_name || 'Company' }}</h2>
        <p class="mb-0" v-if="profile">
          <span :class="'badge ' + (profile.approval_status === 'approved' ? 'bg-success' : profile.approval_status === 'pending' ? 'bg-warning text-dark' : 'bg-danger')">
            {{ profile.approval_status }}
          </span>
          <span class="ms-2">{{ profile.industry }}</span>
        </p>
      </div>
      <button class="btn btn-light" @click="openCreateForm" v-if="profile && profile.approval_status === 'approved'">
        + Create Drive
      </button>
    </div>

    <!-- Pending Approval Notice -->
    <div v-if="profile && profile.approval_status === 'pending'" class="alert alert-warning">
      Your company registration is pending admin approval. You cannot create drives until approved.
    </div>
    <div v-if="profile && profile.approval_status === 'rejected'" class="alert alert-danger">
      Your company registration was rejected. Contact admin for more information.
    </div>

    <!-- Company Overview -->
    <div class="card mb-4" v-if="profile">
      <div class="card-header"><h5 class="mb-0">Overview</h5></div>
      <div class="card-body">
        <p>{{ profile.description || 'No description provided.' }}</p>
        <div class="row">
          <div class="col-md-4"><strong>HR Contact:</strong> {{ profile.hr_contact || '-' }}</div>
          <div class="col-md-4"><strong>Website:</strong> <a :href="profile.website" target="_blank">{{ profile.website || '-' }}</a></div>
          <div class="col-md-4"><strong>Address:</strong> {{ profile.address || '-' }}</div>
        </div>
      </div>
    </div>

    <!-- Create / Edit Drive Form -->
    <div v-if="showDriveForm" class="card mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">{{ editingDriveId ? 'Edit Drive' : 'Create a Drive' }}</h5>
        <button class="btn btn-sm btn-outline-secondary" @click="closeDriveForm">X</button>
      </div>
      <div class="card-body">
        <div v-if="formError" class="alert alert-danger">{{ formError }}</div>
        <form @submit.prevent="saveDrive">
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Job Title</label>
              <input type="text" class="form-control" v-model="driveForm.job_title" required>
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Salary Package</label>
              <input type="text" class="form-control" v-model="driveForm.salary_package" placeholder="e.g. 600000">
            </div>
          </div>
          <div class="mb-3">
            <label class="form-label">Job Description</label>
            <textarea class="form-control" v-model="driveForm.job_description" rows="3"></textarea>
          </div>
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="form-label">Eligibility Branch</label>
              <input type="text" class="form-control" v-model="driveForm.eligibility_branch" placeholder="e.g. Computer Science, All">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Min CGPA</label>
              <input type="number" step="0.1" class="form-control" v-model="driveForm.eligibility_cgpa" min="0" max="10">
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Application Deadline</label>
              <input type="date" class="form-control" v-model="driveForm.deadline_date">
            </div>
          </div>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Location</label>
              <input type="text" class="form-control" v-model="driveForm.location">
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Batch Year</label>
              <input type="number" class="form-control" v-model="driveForm.eligibility_year" min="2024" max="2030">
            </div>
          </div>
          <button type="submit" class="btn btn-success" :disabled="formSaving">
            <span v-if="formSaving" class="spinner-border spinner-border-sm me-1"></span>
            {{ editingDriveId ? 'Update Drive' : 'Create Drive' }}
          </button>
          <button v-if="editingDriveId" type="button" class="btn btn-secondary ms-2" @click="closeDriveForm">Cancel</button>
        </form>
      </div>
    </div>

    <!-- Drives List -->
    <div class="card mb-4">
      <div class="card-header"><h5 class="mb-0">Your Placement Drives</h5></div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr><th>Sr No</th><th>Drive Name</th><th>Package</th><th>Status</th><th>Applicants</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-for="(d, idx) in drives" :key="d.id">
                <td>{{ idx + 1 }}</td>
                <td>{{ d.job_title }}</td>
                <td>{{ d.salary_package || '-' }}</td>
                <td><span :class="'badge badge-' + d.status">{{ d.status }}</span></td>
                <td>{{ d.application_count || 0 }}</td>
                <td>
                  <router-link :to="'/drive/' + d.id" class="btn btn-sm btn-info me-1">View</router-link>
                  <button class="btn btn-sm btn-outline-warning me-1" @click="openEditForm(d)" v-if="d.status !== 'closed'">Edit</button>
                  <router-link v-if="d.status === 'approved'" :to="'/company/drives/' + d.id + '/applications'" class="btn btn-sm btn-primary me-1">
                    Applications
                  </router-link>
                  <button v-if="d.status === 'approved'" class="btn btn-sm btn-secondary" @click="closeDrive(d.id)">Close</button>
                </td>
              </tr>
              <tr v-if="!drives.length"><td colspan="6" class="text-center text-muted">No drives created yet</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api.js'
import { getProfile } from '../store.js'

export default {
  name: 'CompanyDashboard',
  data() {
    return {
      profile: getProfile(),
      drives: [],
      showDriveForm: false,
      editingDriveId: null,
      driveForm: this.emptyDriveForm(),
      formError: '',
      formSaving: false
    }
  },
  created() {
    this.loadDashboard()
  },
  methods: {
    emptyDriveForm() {
      return {
        job_title: '', job_description: '', eligibility_branch: '',
        eligibility_cgpa: 0, eligibility_year: 2025, salary_package: '',
        location: '', deadline_date: ''
      }
    },
    async loadDashboard() {
      try {
        const res = await api.get('/company/dashboard')
        this.profile = res.data.company
        this.drives = res.data.drives
      } catch (err) { console.error(err) }
    },
    openCreateForm() {
      this.editingDriveId = null
      this.driveForm = this.emptyDriveForm()
      this.formError = ''
      this.showDriveForm = true
    },
    openEditForm(drive) {
      this.editingDriveId = drive.id
      this.driveForm = {
        job_title: drive.job_title || '',
        job_description: drive.job_description || '',
        eligibility_branch: drive.eligibility_branch || '',
        eligibility_cgpa: drive.eligibility_cgpa || 0,
        eligibility_year: drive.eligibility_year || 2025,
        salary_package: drive.salary_package || '',
        location: drive.location || '',
        deadline_date: drive.application_deadline ? drive.application_deadline.split('T')[0] : ''
      }
      this.formError = ''
      this.showDriveForm = true
      // Scroll to form
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
    closeDriveForm() {
      this.showDriveForm = false
      this.editingDriveId = null
      this.driveForm = this.emptyDriveForm()
      this.formError = ''
    },
    async saveDrive() {
      this.formError = ''
      this.formSaving = true
      try {
        const payload = { ...this.driveForm }
        if (payload.deadline_date) {
          payload.application_deadline = new Date(payload.deadline_date).toISOString()
        }
        delete payload.deadline_date

        if (this.editingDriveId) {
          // Update existing drive
          await api.put(`/company/drives/${this.editingDriveId}`, payload)
        } else {
          // Create new drive
          await api.post('/company/drives', payload)
        }
        this.closeDriveForm()
        this.loadDashboard()
      } catch (err) {
        this.formError = err.response?.data?.error || 'Failed to save drive'
      }
      this.formSaving = false
    },
    async closeDrive(id) {
      if (!confirm('Close this drive?')) return
      try {
        await api.put(`/company/drives/${id}`, { status: 'closed' })
        this.loadDashboard()
      } catch (err) { alert(err.response?.data?.error || 'Failed') }
    }
  }
}
</script>
