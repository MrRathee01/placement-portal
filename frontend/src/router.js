import { createRouter, createWebHistory } from 'vue-router'
import { isLoggedIn, getRole } from './store.js'

// ─── Views (lazy loaded) ───
import Home from './views/Home.vue'
import Login from './views/Login.vue'
import Register from './views/Register.vue'
import AdminDashboard from './views/AdminDashboard.vue'
import CompanyDashboard from './views/CompanyDashboard.vue'
import StudentDashboard from './views/StudentDashboard.vue'
import Profile from './views/Profile.vue'
import DriveDetails from './views/DriveDetails.vue'
import DriveApplications from './views/DriveApplications.vue'
import StudentApplications from './views/StudentApplications.vue'

const routes = [
  { path: '/', name: 'Home', component: Home, meta: { guest: true } },
  { path: '/login', name: 'Login', component: Login, meta: { guest: true } },
  { path: '/register', name: 'Register', component: Register, meta: { guest: true } },
  
  // Admin routes
  { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard, meta: { requiresAuth: true, role: 'admin' } },
  
  // Company routes
  { path: '/company/dashboard', name: 'CompanyDashboard', component: CompanyDashboard, meta: { requiresAuth: true, role: 'company' } },
  { path: '/company/drives/:id/applications', name: 'DriveApplications', component: DriveApplications, meta: { requiresAuth: true, role: 'company' } },
  
  // Student routes
  { path: '/student/dashboard', name: 'StudentDashboard', component: StudentDashboard, meta: { requiresAuth: true, role: 'student' } },
  { path: '/student/applications', name: 'StudentApplications', component: StudentApplications, meta: { requiresAuth: true, role: 'student' } },
  
  // Shared routes
  { path: '/profile', name: 'Profile', component: Profile, meta: { requiresAuth: true } },
  { path: '/drive/:id', name: 'DriveDetails', component: DriveDetails, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// ─── Navigation Guards ───
router.beforeEach((to, from, next) => {
  // Guest-only pages (login/register)
  if (to.meta.guest && isLoggedIn()) {
    const role = getRole()
    if (role === 'admin') return next('/admin/dashboard')
    if (role === 'company') return next('/company/dashboard')
    if (role === 'student') return next('/student/dashboard')
    return next('/')
  }
  
  // Auth-required pages
  if (to.meta.requiresAuth && !isLoggedIn()) {
    return next('/login')
  }
  
  // Role-specific pages
  if (to.meta.role && getRole() !== to.meta.role) {
    const role = getRole()
    if (role === 'admin') return next('/admin/dashboard')
    if (role === 'company') return next('/company/dashboard')
    if (role === 'student') return next('/student/dashboard')
    return next('/login')
  }
  
  next()
})

export default router
