<template>
  <nav class="navbar navbar-expand-lg navbar-dark" style="background: linear-gradient(135deg, #4361ee, #7209b7);">
    <div class="container-fluid">
      <router-link class="navbar-brand" to="/">🎓 Placement Portal</router-link>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav me-auto">
          <!-- Admin Links -->
          <template v-if="role === 'admin'">
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/dashboard">Dashboard</router-link>
            </li>
          </template>

          <!-- Company Links -->
          <template v-if="role === 'company'">
            <li class="nav-item">
              <router-link class="nav-link" to="/company/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/profile">Profile</router-link>
            </li>
          </template>

          <!-- Student Links -->
          <template v-if="role === 'student'">
            <li class="nav-item">
              <router-link class="nav-link" to="/student/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/student/applications">My Applications</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/profile">Profile</router-link>
            </li>
          </template>
        </ul>

        <ul class="navbar-nav">
          <li class="nav-item">
            <span class="nav-link text-white-50">
              Welcome, <strong>{{ username }}</strong>
              <span class="badge bg-light text-dark ms-1">{{ role }}</span>
            </span>
          </li>
          <li class="nav-item">
            <a class="nav-link cursor-pointer" @click="handleLogout" style="cursor:pointer;">Logout</a>
          </li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script>
import { getUser, getRole, logout } from '../store.js'

export default {
  name: 'Navbar',
  computed: {
    username() {
      const user = getUser()
      return user ? user.username : ''
    },
    role() {
      return getRole()
    }
  },
  methods: {
    handleLogout() {
      logout()
      this.$router.push('/login')
    }
  }
}
</script>
