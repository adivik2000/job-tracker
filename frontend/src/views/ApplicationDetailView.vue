<template>
  <div v-if="store.current" class="max-w-2xl mx-auto">

    <!-- Top section: title and page actions. -->
    <div class="flex items-start justify-between mb-6">
      <div>
        <h1 class="text-2xl font-bold text-gray-800">{{ store.current.role_title }}</h1>
        <p class="text-gray-500 mt-1">{{ store.current.company_name }}</p>
      </div>
      <div class="flex gap-2">
        <button @click="editing = !editing"
          class="text-sm px-3 py-1.5 border border-gray-200 rounded hover:bg-gray-50 transition">
          {{ editing ? 'Cancel' : 'Edit' }}
        </button>
        <button @click="confirmDelete"
          class="text-sm px-3 py-1.5 border border-red-200 text-red-600 rounded hover:bg-red-50 transition">
          Delete
        </button>
      </div>
    </div>

    <!-- Read-only view of the application details. -->
    <div v-if="!editing" class="bg-white rounded-xl border border-gray-100 shadow-sm p-6 mb-6">
      <dl class="grid grid-cols-2 gap-x-6 gap-y-4 text-sm">
        <div>
          <dt class="text-gray-500">Stage</dt>
          <dd><StageTag :stage="store.current.stage" /></dd>
        </div>
        <div>
          <dt class="text-gray-500">Source</dt>
          <dd class="font-medium text-gray-800">{{ store.current.source }}</dd>
        </div>
        <div>
          <dt class="text-gray-500">Applied</dt>
          <dd class="font-medium text-gray-800">{{ store.current.date_applied }}</dd>
        </div>
        <div>
          <dt class="text-gray-500">Follow-up</dt>
          <dd class="font-medium text-gray-800">{{ store.current.follow_up_date || '—' }}</dd>
        </div>
        <div v-if="store.current.jd_url" class="col-span-2">
          <dt class="text-gray-500">JD URL</dt>
          <dd>
            <a :href="store.current.jd_url" target="_blank" rel="noopener"
              class="text-blue-600 hover:underline break-all">{{ store.current.jd_url }}</a>
          </dd>
        </div>
        <div v-if="store.current.notes" class="col-span-2">
          <dt class="text-gray-500">Notes</dt>
          <dd class="font-medium text-gray-800 whitespace-pre-wrap">{{ store.current.notes }}</dd>
        </div>
        <div v-if="store.current.is_cold" class="col-span-2">
          <dd class="text-yellow-600 font-medium text-xs">⚠ Going cold — no update in 7+ days</dd>
        </div>
      </dl>

      <!-- Quick stage buttons let the user move the application fast. -->
      <div class="mt-6 pt-4 border-t border-gray-100">
        <p class="text-xs text-gray-500 mb-2">Move to stage</p>
        <div class="flex flex-wrap gap-2">
          <button v-for="s in STAGES" :key="s"
            @click="changeStage(s)"
            :disabled="s === store.current.stage"
            class="text-xs px-2.5 py-1 rounded border transition"
            :class="s === store.current.stage
              ? 'border-blue-500 bg-blue-50 text-blue-700 cursor-default'
              : 'border-gray-200 hover:border-blue-300 text-gray-600'">
            {{ s }}
          </button>
        </div>
      </div>
    </div>

    <!-- Edit mode shows the same data as a form. -->
    <form v-else @submit.prevent="save" class="bg-white rounded-xl border border-gray-100 shadow-sm p-6 mb-6 flex flex-col gap-4">
      <div class="grid grid-cols-2 gap-4">
        <div class="col-span-2">
          <label class="block text-sm font-medium text-gray-700 mb-1">Company</label>
          <input v-model="form.company_name" type="text" required
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
        <div class="col-span-2">
          <label class="block text-sm font-medium text-gray-700 mb-1">Role</label>
          <input v-model="form.role_title" type="text" required
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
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
        <div class="col-span-2">
          <label class="block text-sm font-medium text-gray-700 mb-1">JD URL</label>
          <input v-model="form.jd_url" type="url"
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
        <div class="col-span-2">
          <label class="block text-sm font-medium text-gray-700 mb-1">Notes</label>
          <textarea v-model="form.notes" rows="3"
            class="w-full border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
      </div>
      <button type="submit" :disabled="saving"
        class="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 text-white font-medium py-2 rounded transition">
        {{ saving ? 'Saving...' : 'Save changes' }}
      </button>
    </form>

    <!-- Interview rounds are stored under the application. -->
    <div class="bg-white rounded-xl border border-gray-100 shadow-sm p-6">
      <h2 class="font-semibold text-gray-800 mb-4">Interview rounds</h2>

      <div v-if="store.current.interview_rounds.length === 0" class="text-gray-400 text-sm mb-4">
        No interview rounds logged yet.
      </div>

      <div v-else class="flex flex-col gap-3 mb-4">
        <div v-for="round in store.current.interview_rounds" :key="round.id"
          class="border border-gray-100 rounded-lg p-3 text-sm">
          <div class="flex items-center justify-between mb-1">
            <span class="font-medium text-gray-800">{{ round.round_type }}</span>
            <div class="flex items-center gap-2">
              <span class="text-xs px-2 py-0.5 rounded-full font-medium"
                :class="{
                  'bg-gray-100 text-gray-600': round.outcome === 'Pending',
                  'bg-green-100 text-green-700': round.outcome === 'Passed',
                  'bg-red-100 text-red-700': round.outcome === 'Failed',
                }">{{ round.outcome }}</span>
              <button @click="deleteRound(round.id)" class="text-gray-300 hover:text-red-400 text-xs">✕</button>
            </div>
          </div>
          <p v-if="round.scheduled_at" class="text-gray-500 text-xs">
            {{ new Date(round.scheduled_at).toLocaleString() }}
          </p>
          <p v-if="round.notes" class="text-gray-600 mt-1">{{ round.notes }}</p>
        </div>
      </div>

      <!-- Add a new round without leaving the page. -->
      <form @submit.prevent="addRound" class="border-t border-gray-100 pt-4 flex flex-col gap-3">
        <p class="text-sm font-medium text-gray-700">Add round</p>
        <div class="grid grid-cols-2 gap-3">
          <select v-model="roundForm.round_type"
            class="border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400">
            <option v-for="t in ROUND_TYPES" :key="t" :value="t">{{ t }}</option>
          </select>
          <select v-model="roundForm.outcome"
            class="border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400">
            <option>Pending</option>
            <option>Passed</option>
            <option>Failed</option>
          </select>
          <input v-model="roundForm.scheduled_at" type="datetime-local"
            class="col-span-2 border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
          <textarea v-model="roundForm.notes" placeholder="Notes" rows="2"
            class="col-span-2 border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400" />
        </div>
        <button type="submit"
          class="self-start bg-gray-800 hover:bg-gray-700 text-white text-sm font-medium px-4 py-2 rounded transition">
          Add round
        </button>
      </form>
    </div>
  </div>

  <div v-else-if="notFound" class="text-center py-16 text-gray-400">Application not found.</div>
  <div v-else class="text-center py-16 text-gray-400">Loading...</div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useApplicationStore } from '@/stores/applications'
import { useToastStore } from '@/stores/toast'
import StageTag from '@/components/StageTag.vue'

const route = useRoute()
const router = useRouter()
const store = useApplicationStore()
const toast = useToastStore()

const SOURCES = ['LinkedIn', 'Referral', 'Cold Email', 'Direct', 'Other']
const STAGES = ['Applied', 'Responded', 'Interview 1', 'Interview 2', 'Offer', 'Rejected', 'Ghosted']
const ROUND_TYPES = ['Phone Screen', 'Technical', 'System Design', 'HR', 'Final', 'Other']

const editing = ref(false)
const saving = ref(false)
const notFound = ref(false)

const form = ref({})
const roundForm = ref({ round_type: 'Phone Screen', outcome: 'Pending', scheduled_at: '', notes: '' })

function syncForm() {
  // Copy the loaded application into the local form state.
  const a = store.current
  if (!a) return
  form.value = {
    company_name: a.company_name,
    role_title: a.role_title,
    jd_url: a.jd_url || '',
    source: a.source,
    stage: a.stage,
    date_applied: a.date_applied,
    follow_up_date: a.follow_up_date || '',
    notes: a.notes || '',
  }
}

watch(() => store.current, syncForm)

onMounted(async () => {
  try {
    await store.fetchOne(Number(route.params.id))
    syncForm()
  } catch {
    notFound.value = true
  }
})

async function changeStage(stage) {
  try {
    // Send the whole record back so the store keeps one source of truth.
    await store.update(store.current.id, { ...store.current, stage })
    toast.add(`Moved to ${stage}`)
  } catch {
    toast.add('Failed to update stage', 'error')
  }
}

async function save() {
  saving.value = true
  try {
    // Convert the form back into the payload shape expected by the API.
    const payload = { ...form.value }
    if (!payload.follow_up_date) payload.follow_up_date = null
    await store.update(store.current.id, payload)
    editing.value = false
    toast.add('Saved')
  } catch (e) {
    toast.add(e.response?.data?.message || 'Save failed', 'error')
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!confirm('Delete this application?')) return
  try {
    await store.remove(store.current.id)
    toast.add('Application deleted')
    router.push('/dashboard')
  } catch {
    toast.add('Failed to delete', 'error')
  }
}

async function addRound() {
  try {
    // Remove empty date values before sending the round payload.
    const payload = { ...roundForm.value }
    if (!payload.scheduled_at) delete payload.scheduled_at
    await store.addInterviewRound(store.current.id, payload)
    roundForm.value = { round_type: 'Phone Screen', outcome: 'Pending', scheduled_at: '', notes: '' }
    toast.add('Round added')
  } catch {
    toast.add('Failed to add round', 'error')
  }
}

async function deleteRound(roundId) {
  try {
    await store.deleteInterviewRound(store.current.id, roundId)
    toast.add('Round deleted')
  } catch {
    toast.add('Failed to delete round', 'error')
  }
}
</script>
