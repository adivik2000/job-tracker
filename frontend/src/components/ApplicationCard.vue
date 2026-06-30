<template>
  <div class="bg-white border border-gray-100 rounded-xl shadow-sm px-4 py-4 flex items-center gap-4 hover:shadow-md transition">

    <div class="flex-1 min-w-0">
      <RouterLink :to="`/applications/${application.id}`"
        class="font-semibold text-gray-800 hover:text-blue-600 transition block truncate">
        {{ application.role_title }}
      </RouterLink>
      <p class="text-sm text-gray-500 truncate">{{ application.company_name }}</p>
    </div>

    <div class="flex items-center gap-3 shrink-0">
      <span class="text-xs text-gray-400 hidden sm:block">{{ application.source }}</span>

      <span v-if="application.is_cold" class="text-xs text-yellow-600 font-medium hidden md:block">⚠ cold</span>

      <StageTag :stage="application.stage" />

      <span class="text-xs text-gray-400 hidden lg:block">{{ application.date_applied }}</span>

      <!-- Quick stage select -->
      <select :value="application.stage"
        @change="$emit('stage-change', application.id, $event.target.value)"
        class="text-xs border border-gray-200 rounded px-2 py-1 text-gray-600 focus:outline-none focus:ring-1 focus:ring-blue-400">
        <option v-for="s in STAGES" :key="s" :value="s">{{ s }}</option>
      </select>

      <button @click="$emit('delete', application.id)"
        class="text-gray-300 hover:text-red-400 transition text-sm leading-none">✕</button>
    </div>
  </div>
</template>

<script setup>
import StageTag from './StageTag.vue'

defineProps({ application: Object })
defineEmits(['stage-change', 'delete'])

const STAGES = ['Applied', 'Responded', 'Interview 1', 'Interview 2', 'Offer', 'Rejected', 'Ghosted']
</script>
