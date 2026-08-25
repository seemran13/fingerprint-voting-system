import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('admin_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export default api

// ---- Auth ----
export const adminLogin = (username, password) => {
  const form = new URLSearchParams()
  form.append('username', username)
  form.append('password', password)
  return api.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
}

// ---- Public elections / candidates ----
export const getActiveElections = () => api.get('/elections')
export const getCandidates = (electionId) => api.get(`/elections/${electionId}/candidates`)

// ---- Admin ----
export const createElection = (payload) => api.post('/admin/elections', payload)
export const listAdminElections = () => api.get('/admin/elections')
export const toggleElection = (id) => api.patch(`/admin/elections/${id}/toggle`)
export const addCandidate = (formData) =>
  api.post('/admin/candidates', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
export const deleteCandidate = (id) => api.delete(`/admin/candidates/${id}`)
export const listVoters = () => api.get('/admin/voters')
export const listAuditLogs = () => api.get('/admin/audit-logs')

// ---- Voter registration ----
export const registerVoter = (formData) =>
  api.post('/voters/register', formData, { headers: { 'Content-Type': 'multipart/form-data' } })

// ---- Voting ----
export const identifyVoter = (formData) =>
  api.post('/voting/identify', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
export const castVote = (payload) => api.post('/voting/cast', payload)

// ---- Results ----
export const getResults = (electionId) => api.get(`/results/${electionId}`)
