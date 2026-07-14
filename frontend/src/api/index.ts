import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' }
})

// 请求拦截器：自动附加JWT Token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('wuyin_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (resp) => resp.data,
  (err) => {
    console.error('API Error:', err)
    return Promise.reject(err)
  }
)

// 首页
export const getHomeInfo = () => api.get('/home/info')
export const getFeatures = () => api.get('/home/features')

// 测评
export const getQuestions = () => api.get('/assessment/questions')
export const getQuestionsGrouped = () => api.get('/assessment/questions/grouped')
export const submitAssessment = (data: { answers: number[]; guest_id?: string; user_id?: number }) =>
  api.post('/assessment/submit', data)
export const getAssessment = (id: number) => api.get(`/assessment/${id}`)

// 分析
export const getSpaReport = (id: number) => api.get(`/analysis/report/${id}`)
export const getFormula = () => api.get('/analysis/formula')

// 干预
export const getTracks = (params?: any) => api.get('/intervention/tracks', { params })
export const getTrackDetail = (id: number) => api.get(`/intervention/track/${id}`)
export const getPrescription = (id: number) => api.get(`/intervention/prescription/${id}`)
export const getCompositePatterns = () => api.get('/intervention/composite-patterns')
export const recordListening = (data: any) => api.post('/intervention/listen', null, { params: data })
export const getListeningHistory = (params: any) => api.get('/intervention/listen/history', { params })

// 档案
export const getArchiveList = (params: any) => api.get('/archive/list', { params })
export const getArchiveTrend = (params: any) => api.get('/archive/trend', { params })
export const exportExcel = (id: number) => `/api/archive/export/excel/${id}`
export const exportPDF = (id: number) => `/api/archive/export/pdf/${id}`
export const exportPDFPopular = (id: number) => `/api/archive/export/pdf-popular/${id}`
export const exportPrescriptionPDF = (id: number) => `/api/archive/export/prescription-pdf/${id}`

// 科研
export const getResearchOverview = () => api.get('/research/stats/overview')
export const getDimensionStats = (dim: string) => api.get(`/research/stats/dimension/${dim}`)
export const exportAllResearch = () => '/api/research/export/all'

// 智库
export const getTheories = () => api.get('/knowledge/theories')
export const getReferences = () => api.get('/knowledge/references')
export const getInnovations = () => api.get('/knowledge/innovations')

// 后台
export const getAdminDashboard = () => api.get('/admin/dashboard')
export const getAdminTracks = () => api.get('/admin/tracks')
export const getAdminUsers = () => api.get('/admin/users')
export const getAdminAssessments = (params: any) => api.get('/admin/assessments', { params })
export const getAdminSettings = () => api.get('/admin/settings')
export const getAdminAuditLogs = (params?: any) => api.get('/admin/audit-logs', { params })
export const updateSetting = (key: string, data: any) => api.put(`/admin/settings/${key}`, data)
export const deleteAssessment = (id: number) => api.delete(`/admin/assessments/${id}`)

export default api
