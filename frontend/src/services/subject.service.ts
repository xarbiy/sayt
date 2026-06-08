import api from './api'
import type { Subject } from '@/types'

export const subjectService = {
  async getAll(): Promise<Subject[]> {
    const { data } = await api.get('/subjects/')
    return data
  },

  async getMandatory(): Promise<Subject[]> {
    const { data } = await api.get('/subjects/mandatory/')
    return data
  },

  async getMain(): Promise<Subject[]> {
    const { data } = await api.get('/subjects/main/')
    return data
  },

  async getById(id: number) {
    const { data } = await api.get(`/subjects/${id}/`)
    return data
  },
}
