import { createApp, h } from 'vue'
import BuddhaToast from '@/components/BuddhaToast.vue'

let currentToast = null

function showToast(message, type = 'success', duration = 3000) {
  // 移除上一个
  if (currentToast) {
    currentToast.unmount()
    currentToast._container?.remove()
    currentToast = null
  }

  const container = document.createElement('div')
  document.body.appendChild(container)

  const app = createApp({
    render() {
      return h(BuddhaToast, {
        message,
        type,
        duration,
        onClose: () => {
          app.unmount()
          container.remove()
          if (currentToast === app) currentToast = null
        },
      })
    },
  })

  app._container = container
  app.mount(container)
  currentToast = app
}

export const toast = {
  success: (msg, duration) => showToast(msg, 'success', duration),
  error: (msg, duration) => showToast(msg, 'error', duration),
  warning: (msg, duration) => showToast(msg, 'warning', duration),
  info: (msg, duration) => showToast(msg, 'info', duration),
}

export default toast
