/**
 * 格式化日期为中文格式
 * @param {string|Date} dateStr
 * @returns {string} 如 "2024年03月15日 14:30"
 */
export function formatDateCN(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return ''
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const h = String(d.getHours()).padStart(2, '0')
  const min = String(d.getMinutes()).padStart(2, '0')
  return `${y}年${m}月${day}日 ${h}:${min}`
}

/**
 * 格式化日期为短中文格式
 * @param {string|Date} dateStr
 * @returns {string} 如 "03月15日"
 */
export function formatDateShortCN(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return ''
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${m}月${day}日`
}
