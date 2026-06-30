<template>
  <div class="fixed top-4 right-4 z-50 flex flex-col gap-2 pointer-events-none">
    <TransitionGroup name="toast">
      <div v-for="toast in store.toasts" :key="toast.id"
        class="pointer-events-auto flex items-start gap-3 px-4 py-3 rounded-xl shadow-lg text-sm font-medium max-w-sm"
        :class="{
          'bg-green-600 text-white': toast.type === 'success',
          'bg-red-600 text-white':   toast.type === 'error',
          'bg-yellow-500 text-white': toast.type === 'warning',
        }">
        <span class="flex-1">{{ toast.message }}</span>
        <button @click="store.remove(toast.id)" class="opacity-75 hover:opacity-100 leading-none">✕</button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { useToastStore } from '@/stores/toast'
const store = useToastStore()
</script>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.25s ease; }
.toast-enter-from { opacity: 0; transform: translateX(1rem); }
.toast-leave-to   { opacity: 0; transform: translateX(1rem); }
</style>
