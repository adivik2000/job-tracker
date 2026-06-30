<template>
  <div class="min-h-screen bg-gray-50">
    <NavBar />
    <main class="max-w-5xl mx-auto px-4 py-8">
      <RouterView />
    </main>
    <ToastNotification />
  </div>
</template>

<script setup>
import NavBar from '@/components/NavBar.vue'
import ToastNotification from '@/components/ToastNotification.vue'
</script>
