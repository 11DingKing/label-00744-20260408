import request from './request'

export const getSetting = () => request.get('/setting/')
export const updateSetting = (data) => request.put('/setting/', data)
export const uploadBackground = (formData) =>
  request.post('/setting/background/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
