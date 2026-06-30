<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-gray-800">Applications</h1>
      <RouterLink to="/applications/new"
        class="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition">
        + Log application
      </RouterLink>
    </div>

    <!-- Tabs let the user filter by stage without reloading the page. -->
    <div class="flex flex-wrap gap-2 mb-6">
      <button v-for="tab in tabs" :key="tab.value"
        @click="activeStage = tab.value"
        class="px-3 py-1.5 rounded-full text-sm font-medium transition border"
        :class="activeStage === tab.value
          ? 'bg-blue-600 text-white border-blue-600'
          : 'bg-white text-gray-600 border-gray-200 hover:border-blue-300'">
        {{ tab.label }}
        <span class="ml-1 text-xs opacity-75">({{ stageCounts[tab.value] ?? 0 }})</span>
      </button>
    </div>

    <div v-if="store.loading" class="text-gray-400 py-12 text-center">Loading...</div>

    <div v-else-if="filtered.length === 0" class="text-gray-400 text-center py-16">
      No applications {{ activeStage ? `with stage "${activeStage}"` : '' }}.
    </div>

    <div v-else class="flex flex-col gap-3">
      <ApplicationCard
        v-for="app in filtered"
        :key="app.id"
        :application="app"
        @stage-change="(id, stage) => quickStage(id, stage)"
        @delete="deleteApp"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useApplicationStore } from '@/stores/applications'
import { useToastStore } from '@/stores/toast'
import ApplicationCard from '@/components/ApplicationCard.vue'

const store = useApplicationStore()
const toast = useToastStore()
const activeStage = ref('')

const STAGES = ['Applied', 'Responded', 'Interview 1', 'Interview 2', 'Offer', 'Rejected', 'Ghosted']
// Use an empty value for the All tab so the filter logic stays simple.
const tabs = [{ value: '', label: 'All' }, ...STAGES.map((s) => ({ value: s, label: s }))]

const filtered = computed(() =>
  activeStage.value
    ? store.applications.filter((a) => a.stage === activeStage.value)
    : store.applications,
)

const stageCounts = computed(() => {
  // Pre-count the list so the tab badges stay cheap to render.
  const counts = { '': store.applications.length }
  for (const s of STAGES) counts[s] = store.applications.filter((a) => a.stage === s).length
  return counts
})

async function quickStage(id, stage) {
  const app = store.applications.find((a) => a.id === id)
  if (!app) return
  try {
    // Update the backend and the local list cache in one step.
    await store.update(id, { ...app, stage })
    toast.add(`Moved to ${stage}`)
  } catch {
    toast.add('Failed to update stage', 'error')
  }
}

async function deleteApp(id) {
  try {
    await store.remove(id)
    toast.add('Application deleted')
  } catch {
    toast.add('Failed to delete', 'error')
  }
}

onMounted(() => store.fetchAll())
</script>
