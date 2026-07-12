<template>
  <div id="app">
    <Navbar v-if="isLoggedIn" />
    <router-view />
  </div>
</template>

<script>
import Navbar from './components/Navbar.vue'
import { isLoggedIn } from './store.js'

export default {
  name: 'App',
  components: { Navbar },
  computed: {
    isLoggedIn() {
      return isLoggedIn()
    }
  }
}
</script>
