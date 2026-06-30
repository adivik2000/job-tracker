import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useApplicationStore = defineStore('applications', () => {
  const applications = ref([])
  const current = ref(null)
  const loading = ref(false)

  async function fetchAll(filters = {}) {
    loading.value = true
    try {
      // Build query params only for filters the user actually selected.
      const params = {}
      if (filters.stage) params.stage = filters.stage
      if (filters.source) params.source = filters.source
      const { data } = await api.get('/api/applications', { params })
      applications.value = data
    } finally {
      loading.value = false
    }
  }

  async function fetchOne(id) {
    const { data } = await api.get(`/api/applications/${id}`)
    current.value = data
  }

  async function create(payload) {
    const { data } = await api.post('/api/applications', payload)
    return data
  }

  async function update(id, payload) {
    const { data } = await api.put(`/api/applications/${id}`, payload)
    // Keep the detail page in sync when the edited item is open.
    if (current.value?.id === id) current.value = data
    // Also update the list cache so the dashboard does not go stale.
    const idx = applications.value.findIndex((a) => a.id === id)
    if (idx !== -1) applications.value[idx] = data
    return data
  }

  async function remove(id) {
    await api.delete(`/api/applications/${id}`)
    applications.value = applications.value.filter((a) => a.id !== id)
    if (current.value?.id === id) current.value = null
  }

  async function addInterviewRound(applicationId, payload) {
    const { data } = await api.post(`/api/applications/${applicationId}/interviews`, payload)
    if (current.value?.id === applicationId) {
      // Add the new round to the open detail view right away.
      current.value.interview_rounds = [...(current.value.interview_rounds || []), data]
    }
    return data
  }

  async function updateInterviewRound(applicationId, roundId, payload) {
    const { data } = await api.put(`/api/applications/${applicationId}/interviews/${roundId}`, payload)
    if (current.value?.id === applicationId) {
      // Replace the edited round in the open detail view.
      const idx = current.value.interview_rounds.findIndex((r) => r.id === roundId)
      if (idx !== -1) current.value.interview_rounds[idx] = data
    }
    return data
  }

  async function deleteInterviewRound(applicationId, roundId) {
    await api.delete(`/api/applications/${applicationId}/interviews/${roundId}`)
    if (current.value?.id === applicationId) {
      // Remove the round from the open detail view after delete.
      current.value.interview_rounds = current.value.interview_rounds.filter((r) => r.id !== roundId)
    }
  }

  async function scrapeJd(url) {
    const { data } = await api.post('/api/scrape', { url })
    return data
  }

  return {
    applications, current, loading,
    fetchAll, fetchOne, create, update, remove,
    addInterviewRound, updateInterviewRound, deleteInterviewRound,
    scrapeJd,
  }
})
