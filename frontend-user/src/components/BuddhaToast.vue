<template>
  <Teleport to="body">
    <Transition name="toast-slide">
      <div v-if="visible" class="buddha-toast" :class="[`buddha-toast--${type}`]">
        <div class="toast-icon-wrap">
          <span class="toast-icon">{{ iconMap[type] }}</span>
        </div>
        <div class="toast-body">
          <p class="toast-message">{{ message }}</p>
        </div>
        <div class="toast-progress" :style="{ animationDuration: duration + 'ms' }"></div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const props = defineProps({
  message: { type: String, default: '' },
  type: { type: String, default: 'success' },
  duration: { type: Number, default: 3000 },
})

const emit = defineEmits(['close'])
const visible = ref(false)

const iconMap = {
  success: '✓',
  error: '✕',
  warning: '⚠',
  info: 'ℹ',
}

onMounted(() => {
  visible.value = true
  setTimeout(() => {
    visible.value = false
    setTimeout(() => emit('close'), 350)
  }, props.duration)
})
</script>

<style lang="scss" scoped>
.buddha-toast {
  position: fixed;
  top: 28px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 99999;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 28px 14px 18px;
  border-radius: 12px;
  backdrop-filter: blur(24px) saturate(1.6);
  box-shadow:
    0 8px 32px rgba(44, 24, 16, 0.12),
    0 2px 8px rgba(44, 24, 16, 0.06),
    inset 0 1px 0 rgba(255, 255, 255, 0.25);
  overflow: hidden;
  min-width: 260px;
  max-width: 480px;

  &--success {
    background: rgba(253, 251, 247, 0.92);
    border: 1px solid rgba(139, 69, 19, 0.15);
    .toast-icon-wrap { background: rgba(46, 125, 50, 0.1); }
    .toast-icon { color: #2E7D32; }
    .toast-progress { background: linear-gradient(90deg, #2E7D32, #66BB6A); }
  }

  &--error {
    background: rgba(253, 248, 247, 0.94);
    border: 1px solid rgba(183, 28, 28, 0.12);
    .toast-icon-wrap { background: rgba(183, 28, 28, 0.08); }
    .toast-icon { color: #B71C1C; }
    .toast-progress { background: linear-gradient(90deg, #B71C1C, #EF5350); }
  }

  &--warning {
    background: rgba(253, 251, 245, 0.94);
    border: 1px solid rgba(230, 162, 60, 0.18);
    .toast-icon-wrap { background: rgba(230, 162, 60, 0.1); }
    .toast-icon { color: #E6A23C; }
    .toast-progress { background: linear-gradient(90deg, #E6A23C, #F5C76E); }
  }

  &--info {
    background: rgba(247, 250, 253, 0.94);
    border: 1px solid rgba(91, 126, 145, 0.15);
    .toast-icon-wrap { background: rgba(91, 126, 145, 0.08); }
    .toast-icon { color: #5B7E91; }
    .toast-progress { background: linear-gradient(90deg, #5B7E91, #90B4C6); }
  }
}

.toast-icon-wrap {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.toast-icon {
  font-size: 16px;
  font-weight: 700;
  line-height: 1;
}

.toast-message {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 14px;
  color: #2C1810;
  line-height: 1.5;
  font-weight: 450;
}

.toast-progress {
  position: absolute;
  bottom: 0;
  left: 0;
  height: 2.5px;
  width: 100%;
  animation: toast-shrink linear forwards;
  border-radius: 0 0 12px 12px;
  opacity: 0.7;
}

@keyframes toast-shrink {
  from { width: 100%; }
  to { width: 0%; }
}

.toast-slide-enter-active {
  animation: toast-in 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}

.toast-slide-leave-active {
  animation: toast-out 0.3s cubic-bezier(0.55, 0, 1, 0.45);
}

@keyframes toast-in {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(-18px) scale(0.92);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0) scale(1);
  }
}

@keyframes toast-out {
  from {
    opacity: 1;
    transform: translateX(-50%) translateY(0) scale(1);
  }
  to {
    opacity: 0;
    transform: translateX(-50%) translateY(-14px) scale(0.95);
  }
}
</style>
