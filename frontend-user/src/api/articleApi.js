import request from './request'

export const generateArticle = (data) => request.post('/article/generate', data)
export const crawlUrl = (data) => request.post('/article/crawl', data)
export const getStyles = () => request.get('/article/styles')
