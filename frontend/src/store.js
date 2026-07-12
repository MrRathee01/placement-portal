import { reactive } from 'vue'

// ─── Simple reactive store for auth state ───
// Uses localStorage to persist across page refreshes

const state = reactive({
  token: localStorage.getItem('token') || null,
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  profile: JSON.parse(localStorage.getItem('profile') || 'null')
})

// ─── Actions ───

export function setAuth(token, user, profile) {
  state.token = token
  state.user = user
  state.profile = profile
  localStorage.setItem('token', token)
  localStorage.setItem('user', JSON.stringify(user))
  localStorage.setItem('profile', JSON.stringify(profile))
}

export function logout() {
  state.token = null
  state.user = null
  state.profile = null
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  localStorage.removeItem('profile')
}

export function updateProfile(profile) {
  state.profile = profile
  localStorage.setItem('profile', JSON.stringify(profile))
}

// ─── Getters ───

export function getToken() {
  return state.token
}

export function getUser() {
  return state.user
}

export function getProfile() {
  return state.profile
}

export function isLoggedIn() {
  return !!state.token
}

export function getRole() {
  return state.user ? state.user.role : null
}

export default state
