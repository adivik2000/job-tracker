import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useCompanyStore = defineStore('companies', () => {
  const companies = ref([])

  async function fetchAll() {
    const { data } = await api.get('/api/companies')
    companies.value = data
  }

  async function create(payload) {
    const { data } = await api.post('/api/companies', payload)
    companies.value.push(data)
    return data
  }

  return { companies, fetchAll, create }
})
