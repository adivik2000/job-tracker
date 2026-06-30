<template>
  <nav class="bg-blue-700 text-white px-6 py-3 flex items-center justify-between">
    <RouterLink to="/dashboard" class="text-xl font-bold tracking-wide">📋 Job Tracker</RouterLink>

    <div class="flex items-center gap-6 text-sm font-medium">
      <template v-if="auth.isAuthenticated">
        <RouterLink to="/dashboard" class="hover:text-blue-200">Applications</RouterLink>
        <RouterLink to="/analytics" class="hover:text-blue-200">Analytics</RouterLink>
        <span class="text-blue-300 text-xs">{{ auth.user?.username }}</span>
        <button @click="auth.logout" class="hover:text-blue-200">Logout</button>
      </template>

      <template v-else>
        <RouterLink to="/login" class="hover:text-blue-200">Login</RouterLink>
        <RouterLink to="/register"
          class="bg-white text-blue-700 px-3 py-1 rounded hover:bg-blue-100">
          Register
        </RouterLink>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
const auth = useAuthStore()
</script>
