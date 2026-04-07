import request from './request'

export const getHistoryList = (params) => request.get('/history/', { params })
export const getHistoryDetail = (id) => request.get(`/history/${id}`)
export const deleteHistory = (id) => request.delete(`/history/${id}`)
