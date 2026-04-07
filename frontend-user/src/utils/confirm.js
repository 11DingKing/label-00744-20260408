import { createApp, h } from 'vue'
import BuddhaConfirm from '@/components/BuddhaConfirm.vue'

export function confirm({
  title = '提示',
  message = '',
  type = 'warning',
  confirmText = '确定',
  cancelText = '取消',
} = {}) {
  return new Promise((resolve, reject) => {
    const container = document.createElement('div')
    document.body.appendChild(container)

    const app = createApp({
      render() {
        return h(BuddhaConfirm, {
          title,
          message,
          type,
          confirmText,
          cancelText,
          onConfirm: () => {
            app.unmount()
            container.remove()
            resolve(true)
          },
          onCancel: () => {
            app.unmount()
            container.remove()
            reject(new Error('cancelled'))
          },
        })
      },
    })

    app.mount(container)
  })
}

export default confirm
