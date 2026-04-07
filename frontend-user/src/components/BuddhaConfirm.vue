<template>
  <Teleport to="body">
    <Transition name="confirm-fade">
      <div v-if="visible" class="confirm-overlay" @click.self="handleCancel">
        <Transition name="confirm-scale">
          <div v-if="visible" class="confirm-dialog">
            <div class="confirm-icon-area">
              <div class="confirm-icon-ring" :class="[`ring--${type}`]">
                <span class="confirm-icon-char">{{ iconChar }}</span>
              </div>
            </div>
            <h3 class="confirm-title">{{ title }}</h3>
            <p class="confirm-message">{{ message }}</p>
            <div class="confirm-actions">
              <button class="confirm-btn confirm-btn--cancel" @click="handleCancel">
                {{ cancelText }}
              </button>
              <button
                class="confirm-btn confirm-btn--ok"
                :class="[`btn--${type}`]"
                @click="handleConfirm"
              >
                {{ confirmText }}
              </button>
            </div>
          </div>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const props = defineProps({
  title: { type: String, default: '提示' },
  message: { type: String, default: '' },
  type: { type: String, default: 'warning' },
  confirmText: { type: String, default: '确定' },
  cancelText: { type: String, default: '取消' },
})

const emit = defineEmits(['confirm', 'cancel'])
const visible = ref(false)

const iconChar = computed(() => {
  const map = { warning: '?', danger: '!', info: 'i', success: '✓' }
  return map[props.type] || '?'
})

onMounted(() => { visible.value = true })

function handleConfirm() {
  visible.value = false
  setTimeout(() => emit('confirm'), 250)
}

function handleCancel() {
  visible.value = false
  setTimeout(() => emit('cancel'), 250)
}
</script>

<style lang="scss" scoped>
.confirm-overlay {
  position: fixed;
  inset: 0;
  z-index: 99998;
  background: rgba(44, 24, 16, 0.35);
  backdrop-filter: blur(6px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.confirm-dialog {
  width: 380px;
  background: #FDFBF7;
  border-radius: 16px;
  padding: 36px 32px 28px;
  box-shadow:
    0 20px 60px rgba(44, 24, 16, 0.18),
    0 4px 16px rgba(44, 24, 16, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  text-align: center;
}

.confirm-icon-area {
  margin-bottom: 20px;
}

.confirm-icon-ring {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 2.5px solid;

  &.ring--warning {
    border-color: #E6A23C;
    background: rgba(230, 162, 60, 0.08);
    .confirm-icon-char { color: #E6A23C; }
  }

  &.ring--danger {
    border-color: #B71C1C;
    background: rgba(183, 28, 28, 0.06);
    .confirm-icon-char { color: #B71C1C; }
  }

  &.ring--info {
    border-color: #5B7E91;
    background: rgba(91, 126, 145, 0.06);
    .confirm-icon-char { color: #5B7E91; }
  }

  &.ring--success {
    border-color: #2E7D32;
    background: rgba(46, 125, 50, 0.06);
    .confirm-icon-char { color: #2E7D32; }
  }
}

.confirm-icon-char {
  font-size: 24px;
  font-weight: 700;
  font-family: 'Noto Sans SC', sans-serif;
}

.confirm-title {
  font-family: 'Noto Serif SC', serif;
  font-size: 18px;
  font-weight: 600;
  color: #2C1810;
  margin-bottom: 10px;
}

.confirm-message {
  font-family: 'Noto Sans SC', sans-serif;
  font-size: 14px;
  color: #6B5B4F;
  line-height: 1.6;
  margin-bottom: 28px;
}

.confirm-actions {
  display: flex;
  gap: 12px;
}

.confirm-btn {
  flex: 1;
  height: 42px;
  border-radius: 10px;
  font-family: 'Noto Sans SC', sans-serif;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  border: none;
  letter-spacing: 1px;

  &--cancel {
    background: #EDE5D8;
    color: #6B5B4F;

    &:hover {
      background: #E0D5C4;
    }
  }

  &--ok {
    color: white;

    &.btn--warning {
      background: linear-gradient(135deg, #E6A23C, #F0B95A);
      &:hover { box-shadow: 0 4px 14px rgba(230, 162, 60, 0.35); }
    }

    &.btn--danger {
      background: linear-gradient(135deg, #B71C1C, #D32F2F);
      &:hover { box-shadow: 0 4px 14px rgba(183, 28, 28, 0.3); }
    }

    &.btn--info {
      background: linear-gradient(135deg, #5B7E91, #7A9FB2);
      &:hover { box-shadow: 0 4px 14px rgba(91, 126, 145, 0.3); }
    }

    &.btn--success {
      background: linear-gradient(135deg, #2E7D32, #43A047);
      &:hover { box-shadow: 0 4px 14px rgba(46, 125, 50, 0.3); }
    }
  }

  &:active {
    transform: scale(0.97);
  }
}

.confirm-fade-enter-active { transition: opacity 0.25s ease; }
.confirm-fade-leave-active { transition: opacity 0.2s ease; }
.confirm-fade-enter-from,
.confirm-fade-leave-to { opacity: 0; }

.confirm-scale-enter-active {
  animation: dialog-in 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}
.confirm-scale-leave-active {
  animation: dialog-out 0.2s ease;
}

@keyframes dialog-in {
  from { opacity: 0; transform: scale(0.88) translateY(10px); }
  to { opacity: 1; transform: scale(1) translateY(0); }
}

@keyframes dialog-out {
  from { opacity: 1; transform: scale(1); }
  to { opacity: 0; transform: scale(0.92); }
}
</style>
