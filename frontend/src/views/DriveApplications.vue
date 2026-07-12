<template>
  <div class="container py-4">
    <button class="btn btn-outline-secondary mb-3" @click="$router.back()">← Back</button>

    <div v-if="drive" class="page-header">
      <h2>Applications for: {{ drive.job_title }}</h2>
      <p class="text-muted">{{ drive.company_name }} | {{ drive.status }}</p>
    </div>

    <div v-if="message" class="alert" :class="messageError ? 'alert-danger' : 'alert-success'">{{ message }}</div>

    <!-- Application Pipeline Summary -->
    <div class="row mb-4" v-if="applications.length">
      <div class="col">
        <div class="d-flex gap-3 flex-wrap">
          <span class="badge bg-info fs-6 py-2 px-3">Applied: {{ statusCount('applied') }}</span>
          <span class="badge fs-6 py-2 px-3" style="background:#e67e22;">Interview: {{ statusCount('interview_scheduled') }}</span>
          <span class="badge fs-6 py-2 px-3" style="background:#6c5ce7;">Shortlisted: {{ statusCount('shortlisted') }}</span>
          <span class="badge bg-success fs-6 py-2 px-3">Selected: {{ statusCount('selected') }}</span>
          <span class="badge bg-danger fs-6 py-2 px-3">Rejected: {{ statusCount('rejected') }}</span>
        </div>
      </div>
    </div>

    <!-- Interview Schedule Modal -->
    <div v-if="showInterviewForm" class="card mb-4 border-warning">
      <div class="card-header bg-warning text-dark d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Schedule Interview — {{ interviewApp?.student_name }}</h5>
        <button class="btn btn-sm btn-outline-dark" @click="showInterviewForm = false">X</button>
      </div>
      <div class="card-body">
        <form @submit.prevent="scheduleInterview">
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="form-label">Interview Date & Time</label>
              <input type="datetime-local" class="form-control" v-model="interviewData.interview_date" required>
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Mode</label>
              <select class="form-select" v-model="interviewData.interview_mode">
                <option value="Online">Online (Video Call)</option>
                <option value="In-person">In-person</option>
                <option value="Phone">Phone</option>
              </select>
            </div>
            <div class="col-md-4 mb-3">
              <label class="form-label">Link / Venue</label>
              <input type="text" class="form-control" v-model="interviewData.interview_link" placeholder="Meet/Zoom link or Room no.">
            </div>
          </div>
          <div class="mb-3">
            <label class="form-label">Notes for Student (optional)</label>
            <textarea class="form-control" v-model="interviewData.remarks" rows="2" placeholder="e.g. Prepare DSA questions, bring ID card..."></textarea>
          </div>
          <button type="submit" class="btn btn-warning" :disabled="formSaving">
            <span v-if="formSaving" class="spinner-border spinner-border-sm me-1"></span>
            Confirm Interview
          </button>
        </form>
      </div>
    </div>

    <!-- Applications Table -->
    <div class="card">
      <div class="card-header">
        <h5 class="mb-0">Received Applications ({{ applications.length }})</h5>
      </div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>Student</th>
                <th>Branch</th>
                <th>CGPA</th>
                <th>Interview</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in applications" :key="app.id">
                <td>
                  <strong>{{ app.student_name }}</strong>
                  <br><small class="text-muted">{{ app.student_email || '' }}</small>
                  <br>
                  <a v-if="app.student_resume" :href="'http://localhost:5000' + app.student_resume" target="_blank" class="btn btn-sm btn-outline-info mt-1">
                    View Resume
                  </a>
                  <span v-else class="text-muted"><small>No resume</small></span>
                </td>
                <td>{{ app.student_branch || '-' }}</td>
                <td>{{ app.student_cgpa || '-' }}</td>
                <td>
                  <template v-if="app.interview_date">
                    <small>
                      <strong>{{ formatDate(app.interview_date) }}</strong><br>
                      {{ app.interview_mode || '' }}<br>
                      <span v-if="app.interview_link" class="text-primary">{{ app.interview_link }}</span>
                    </small>
                  </template>
                  <span v-else class="text-muted">—</span>
                </td>
                <td><span :class="statusBadgeClass(app.status)">{{ formatStatus(app.status) }}</span></td>
                <td>
                  <!-- Step-by-step process buttons based on current status -->
                  <div class="d-flex flex-column gap-1">
                    <!-- Applied → Schedule Interview -->
                    <button v-if="app.status === 'applied'" class="btn btn-sm btn-warning" @click="openInterviewForm(app)">
                      Schedule Interview
                    </button>

                    <!-- Interview Scheduled → Shortlist or Reject -->
                    <template v-if="app.status === 'interview_scheduled'">
                      <button class="btn btn-sm btn-primary" @click="updateStatus(app.id, 'shortlisted')">Shortlist</button>
                      <button class="btn btn-sm btn-outline-danger" @click="updateStatus(app.id, 'rejected')">Reject</button>
                    </template>

                    <!-- Shortlisted → Select or Reject -->
                    <template v-if="app.status === 'shortlisted'">
                      <button class="btn btn-sm btn-success" @click="openFinalResult(app)">Select (Final Result)</button>
                      <button class="btn btn-sm btn-outline-danger" @click="updateStatus(app.id, 'rejected')">Reject</button>
                    </template>

                    <!-- Selected or Rejected — show notes input -->
                    <template v-if="app.status === 'selected' || app.status === 'rejected'">
                      <small class="text-muted">{{ app.remarks || 'No remarks' }}</small>
                    </template>

                    <!-- Interview notes -->
                    <small v-if="app.interview_notes" class="text-muted mt-1">Notes: {{ app.interview_notes }}</small>
                  </div>
                </td>
              </tr>
              <tr v-if="!applications.length"><td colspan="6" class="text-center text-muted">No applications received</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Final Result Modal -->
    <div v-if="showFinalResult" class="card mt-4 border-success">
      <div class="card-header bg-success text-white d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Confirm Selection — {{ finalApp?.student_name }}</h5>
        <button class="btn btn-sm btn-outline-light" @click="showFinalResult = false">X</button>
      </div>
      <div class="card-body">
        <p>You are about to mark <strong>{{ finalApp?.student_name }}</strong> as <strong>Selected</strong> for this drive. This will create a placement record.</p>
        <div class="mb-3">
          <label class="form-label">Remarks / Offer Details (optional)</label>
          <textarea class="form-control" v-model="finalRemarks" rows="2" placeholder="e.g. Offer letter will be sent via email within 7 days..."></textarea>
        </div>
        <div class="mb-3">
          <label class="form-label">Interview Feedback (optional)</label>
          <textarea class="form-control" v-model="finalNotes" rows="2" placeholder="e.g. Strong in system design, good communication..."></textarea>
        </div>
        <button class="btn btn-success" @click="confirmSelection" :disabled="formSaving">
          <span v-if="formSaving" class="spinner-border spinner-border-sm me-1"></span>
          Confirm Selection
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import api from '../api.js'

export default {
  name: 'DriveApplications',
  data() {
    return {
      drive: null,
      applications: [],
      message: '',
      messageError: false,
      // Interview scheduling
      showInterviewForm: false,
      interviewApp: null,
      interviewData: {
        interview_date: '',
        interview_mode: 'Online',
        interview_link: '',
        remarks: ''
      },
      // Final result
      showFinalResult: false,
      finalApp: null,
      finalRemarks: '',
      finalNotes: '',
      formSaving: false
    }
  },
  created() {
    this.loadApplications()
  },
  methods: {
    async loadApplications() {
      const driveId = this.$route.params.id
      try {
        const res = await api.get(`/company/drives/${driveId}/applications`)
        this.drive = res.data.drive
        this.applications = res.data.applications
      } catch (err) { console.error(err) }
    },
    statusCount(status) {
      return this.applications.filter(a => a.status === status).length
    },
    statusBadgeClass(status) {
      const map = {
        applied: 'badge badge-applied',
        interview_scheduled: 'badge bg-warning text-dark',
        shortlisted: 'badge badge-shortlisted',
        selected: 'badge badge-selected',
        rejected: 'badge badge-rejected'
      }
      return map[status] || 'badge bg-secondary'
    },
    formatStatus(status) {
      return status.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())
    },
    // ─── Interview Scheduling ───
    openInterviewForm(app) {
      this.interviewApp = app
      this.interviewData = {
        interview_date: '',
        interview_mode: 'Online',
        interview_link: '',
        remarks: ''
      }
      this.showInterviewForm = true
      this.showFinalResult = false
    },
    async scheduleInterview() {
      this.formSaving = true
      try {
        await api.put(`/company/applications/${this.interviewApp.id}/status`, {
          status: 'interview_scheduled',
          interview_date: this.interviewData.interview_date,
          interview_mode: this.interviewData.interview_mode,
          interview_link: this.interviewData.interview_link,
          remarks: this.interviewData.remarks
        })
        this.message = `Interview scheduled for ${this.interviewApp.student_name}`
        this.messageError = false
        this.showInterviewForm = false
        this.loadApplications()
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed'
        this.messageError = true
      }
      this.formSaving = false
    },
    // ─── Status Updates ───
    async updateStatus(appId, status) {
      try {
        await api.put(`/company/applications/${appId}/status`, { status })
        this.message = `Application ${this.formatStatus(status)} successfully`
        this.messageError = false
        this.loadApplications()
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed'
        this.messageError = true
      }
    },
    // ─── Final Selection ───
    openFinalResult(app) {
      this.finalApp = app
      this.finalRemarks = ''
      this.finalNotes = ''
      this.showFinalResult = true
      this.showInterviewForm = false
    },
    async confirmSelection() {
      this.formSaving = true
      try {
        await api.put(`/company/applications/${this.finalApp.id}/status`, {
          status: 'selected',
          remarks: this.finalRemarks,
          interview_notes: this.finalNotes
        })
        this.message = `${this.finalApp.student_name} has been selected!`
        this.messageError = false
        this.showFinalResult = false
        this.loadApplications()
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed'
        this.messageError = true
      }
      this.formSaving = false
    },
    formatDate(dateStr) {
      if (!dateStr) return '-'
      return new Date(dateStr).toLocaleString('en-IN', {
        day: 'numeric', month: 'short', year: 'numeric',
        hour: '2-digit', minute: '2-digit'
      })
    }
  }
}
</script>
