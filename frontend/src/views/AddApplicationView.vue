<template>
  <div class="max-w-xl mx-auto">
    <h1 class="text-2xl font-bold text-gray-800 mb-6">Log application</h1>

    <form @submit.prevent="submit" class="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex flex-col gap-4">

      <!-- Optional scrape step can fill the form from a job description page. -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">JD URL (optional — auto-fill)</label>
        <div class="flex gap-2">
          <input v-model="form.jd_url" type="url" placeholder="https://..."
            class="flex-1 border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
          <button type="button" @click="scrape" :disabled="scraping || !form.jd_url"
            class="bg-gray-100 hover:bg-gray-200 disabled:opacity-50 text-gray-700 text-sm px-3 py-2 rounded transition">
            {{ scraping ? '...' : 'Scrape' }}
          </button>
        </div>
        <p v-if="scrapeError" class="text-xs text-red-500 mt-1">{{ scrapeError }}</p>
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">Company *</label>
        <input v-model="form.company_name" type="text" required
          class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">Role *</label>
        <input v-model="form.role_title" type="text" required
          class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Source</label>
          <select v-model="form.source"
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400">
            <option v-for="s in SOURCES" :key="s" :value="s">{{ s }}</option>
          </select>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Stage</label>
          <select v-model="form.stage"
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400">
            <option v-for="s in STAGES" :key="s" :value="s">{{ s }}</option>
          </select>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Date applied</label>
          <input v-model="form.date_applied" type="date"
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Follow-up date</label>
          <input v-model="form.follow_up_date" type="date"
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">Notes</label>
        <textarea v-model="form.notes" rows="3"
          class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
      </div>

      <p v-if="error" class="text-red-500 text-sm">{{ error }}</p>

      <div class="flex gap-3">
        <button type="submit" :disabled="loading"
          class="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white font-medium py-2 rounded transition">
          {{ loading ? 'Saving...' : 'Save application' }}
        </button>
        <RouterLink to="/dashboard"
          class="px-4 py-2 border border-gray-200 rounded text-sm text-gray-600 hover:bg-gray-50 transition">
          Cancel
        </RouterLink>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useApplicationStore } from '@/stores/applications'
import { useToastStore } from '@/stores/toast'

const router = useRouter()
const store = useApplicationStore()
const toast = useToastStore()

const SOURCES = ['LinkedIn', 'Referral', 'Cold Email', 'Direct', 'Other']
const STAGES = ['Applied', 'Responded', 'Interview 1', 'Interview 2', 'Offer', 'Rejected', 'Ghosted']

const today = new Date().toISOString().slice(0, 10)

const form = ref({
  company_name: '',
  role_title: '',
  jd_url: '',
  source: 'LinkedIn',
  stage: 'Applied',
  date_applied: today,
  follow_up_date: '',
  notes: '',
})

const loading = ref(false)
const error = ref('')
const scraping = ref(false)
const scrapeError = ref('')

async function scrape() {
  scraping.value = true
  scrapeError.value = ''
  try {
    // Pull whatever the scraper can infer, then keep any manual input the user already typed.
    const result = await store.scrapeJd(form.value.jd_url)
    if (result.error) {
      scrapeError.value = `Scrape failed: ${result.error}`
    } else {
      if (result.company && !form.value.company_name) form.value.company_name = result.company
      if (result.role && !form.value.role_title) form.value.role_title = result.role
    }
  } catch {
    scrapeError.value = 'Could not reach the URL'
  } finally {
    scraping.value = false
  }
}

async function submit() {
  error.value = ''
  loading.value = true
  try {
    // Drop empty optional fields before sending the request.
    const payload = { ...form.value }
    if (!payload.follow_up_date) delete payload.follow_up_date
    if (!payload.jd_url) delete payload.jd_url
    await store.create(payload)
    toast.add('Application logged')
    router.push('/dashboard')
  } catch (e) {
    error.value = e.response?.data?.message || 'Failed to save'
  } finally {
    loading.value = false
  }
}
</script>
