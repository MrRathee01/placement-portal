<template>
  <div class="home-page min-vh-100 d-flex flex-column bg-light">
    <!-- Navbar for Landing Page -->
    <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm py-3 sticky-top">
      <div class="container">
        <router-link class="navbar-brand fw-bold text-primary d-flex align-items-center" to="/">
          <span class="fs-4 me-2">🎓</span> Placement Portal
        </router-link>
        <div class="d-flex gap-2">
          <router-link to="/login" class="btn btn-outline-primary fw-medium px-4">Login</router-link>
          <router-link to="/register" class="btn btn-primary fw-medium px-4 shadow-sm">Sign Up</router-link>
        </div>
      </div>
    </nav>

    <!-- Hero Section -->
    <section class="hero-section flex-grow-1 d-flex align-items-center py-5 position-relative overflow-hidden">
      <!-- Decorative background elements -->
      <div class="position-absolute top-0 start-0 w-100 h-100" style="background: linear-gradient(135deg, rgba(67, 97, 238, 0.05) 0%, rgba(114, 9, 183, 0.05) 100%); z-index: 0;"></div>
      
      <div class="container text-center position-relative" style="z-index: 1;">
        <div class="d-inline-flex align-items-center mb-4 px-3 py-2 bg-primary bg-opacity-10 text-primary rounded-pill fw-semibold border border-primary border-opacity-25 shadow-sm" style="font-size: 0.9rem;">
          <span class="me-2">🚀</span> Virtual Campus Hiring Solution
        </div>
        
        <h1 class="display-3 fw-bold mb-4 text-dark tracking-tight">
          Hire Smarter. Faster. Better with <br/>
          <span class="text-primary" style="background: -webkit-linear-gradient(45deg, #4361ee, #7209b7); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Placement Portal</span>
        </h1>
        
        <p class="lead text-muted mb-5 mx-auto" style="max-width: 750px; font-size: 1.25rem; line-height: 1.6;">
          End-to-end virtual campus hiring solution for startups to large enterprises. 
          Connect with top talent from our institution seamlessly and accelerate your career.
        </p>
        
        <div class="d-flex flex-column flex-sm-row justify-content-center gap-3 mb-5 pb-4">
          <router-link to="/register" class="btn btn-primary btn-lg px-5 shadow rounded-pill d-flex align-items-center justify-content-center">
            Get Started <span class="ms-2">→</span>
          </router-link>
          <router-link to="/login" class="btn btn-outline-secondary btn-lg px-5 bg-white rounded-pill">
            Explore Dashboard
          </router-link>
        </div>

        <!-- Stats Section -->
        <div class="row text-center mt-5 pt-5 border-top border-2 border-light">
          <div class="col-md-4 mb-4">
            <div class="p-3">
              <h2 class="display-5 fw-bold text-primary mb-1">50+</h2>
              <p class="text-muted fw-medium mb-0">Partner Companies</p>
            </div>
          </div>
          <div class="col-md-4 mb-4">
            <div class="p-3">
              <h2 class="display-5 fw-bold text-primary mb-1">1000+</h2>
              <p class="text-muted fw-medium mb-0">Students Connected</p>
            </div>
          </div>
          <div class="col-md-4 mb-4">
            <div class="p-3">
              <h2 class="display-5 fw-bold text-primary mb-1">95%</h2>
              <p class="text-muted fw-medium mb-0">Placement Success</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.tracking-tight {
  letter-spacing: -0.025em;
}
</style>
