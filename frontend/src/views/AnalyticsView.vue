<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-6">Analytics</h1>

    <div v-if="loading" class="text-gray-400 py-12 text-center">Loading...</div>

    <template v-else-if="data">

      <!-- Summary stat -->
      <div class="mb-8">
        <p class="text-4xl font-bold text-blue-600">{{ data.total }}</p>
        <p class="text-gray-500 text-sm">total applications</p>
      </div>

      <!-- Conversion funnel -->
      <div class="bg-white rounded-xl border border-gray-100 shadow-sm p-6 mb-6">
        <h2 class="font-semibold text-gray-800 mb-4">Conversion funnel</h2>
        <div class="flex flex-col gap-2">
          <div v-for="(count, stage) in data.funnel" :key="stage" class="flex items-center gap-3">
            <span class="w-28 text-sm text-gray-600 shrink-0">{{ stage }}</span>
            <div class="flex-1 bg-gray-100 rounded-full h-4 overflow-hidden">
              <div class="h-4 rounded-full transition-all"
                :class="stageColor(stage)"
                :style="{ width: data.total ? (count / data.total * 100) + '%' : '0%' }" />
            </div>
            <span class="w-8 text-right text-sm font-medium text-gray-800">{{ count }}</span>
          </div>
        </div>
      </div>

      <!-- Source breakdown -->
      <div v-if="data.source_breakdown.length" class="bg-white rounded-xl border border-gray-100 shadow-sm p-6 mb-6">
        <h2 class="font-semibold text-gray-800 mb-4">Source breakdown</h2>
        <table class="w-full text-sm">
          <thead>
            <tr class="text-left text-gray-500 border-b border-gray-100">
              <th class="pb-2 font-medium">Source</th>
              <th class="pb-2 font-medium text-right">Applications</th>
              <th class="pb-2 font-medium text-right">Response rate</th>
              <th class="pb-2 font-medium text-right">Offer rate</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in data.source_breakdown" :key="row.source"
              class="border-b border-gray-50 last:border-0">
              <td class="py-2 font-medium text-gray-800">{{ row.source }}</td>
              <td class="py-2 text-right text-gray-600">{{ row.total }}</td>
              <td class="py-2 text-right text-gray-600">{{ row.response_rate }}%</td>
              <td class="py-2 text-right font-medium"
                :class="row.offer_rate > 0 ? 'text-green-600' : 'text-gray-400'">
                {{ row.offer_rate }}%
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Cold applications -->
      <div v-if="data.cold_applications.length" class="bg-white rounded-xl border border-yellow-200 shadow-sm p-6">
        <h2 class="font-semibold text-gray-800 mb-1">Going cold</h2>
        <p class="text-xs text-gray-500 mb-4">No update in 7+ days, still active</p>
        <div class="flex flex-col gap-2">
          <RouterLink v-for="app in data.cold_applications" :key="app.id"
            :to="`/applications/${app.id}`"
            class="flex items-center justify-between text-sm px-3 py-2 rounded-lg bg-yellow-50 hover:bg-yellow-100 transition">
            <div>
              <span class="font-medium text-gray-800">{{ app.role_title }}</span>
              <span class="text-gray-500 ml-2">{{ app.company_name }}</span>
            </div>
            <div class="flex items-center gap-3">
              <StageTag :stage="app.stage" />
              <span class="text-xs text-yellow-700 font-medium">{{ app.days_cold }}d cold</span>
            </div>
          </RouterLink>
        </div>
      </div>

    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import StageTag from '@/components/StageTag.vue'

const loading = ref(true)
const data = ref(null)

function stageColor(stage) {
  const map = {
    Applied: 'bg-blue-400',
    Responded: 'bg-yellow-400',
    'Interview 1': 'bg-purple-400',
    'Interview 2': 'bg-purple-600',
    Offer: 'bg-green-500',
    Rejected: 'bg-red-400',
    Ghosted: 'bg-gray-400',
  }
  return map[stage] || 'bg-gray-300'
}

onMounted(async () => {
  try {
    const { data: result } = await api.get('/api/analytics')
    data.value = result
  } finally {
    loading.value = false
  }
})
</script>
