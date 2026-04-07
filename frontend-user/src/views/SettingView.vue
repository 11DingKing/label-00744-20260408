<template>
  <div class="setting-page">
    <div class="page-header animate-fade-in">
      <h2 class="page-title">个性化设置</h2>
      <p class="page-desc">自定义你的阅读体验</p>
    </div>

    <div class="setting-sections">
      <!-- 背景设置（独立组件） -->
      <BackgroundSetting :modelValue="form" @update:modelValue="onFormUpdate" />

      <!-- 字体设置（独立组件） -->
      <FontSetting :modelValue="form" @update:modelValue="onFormUpdate" />

      <!-- 主题色 -->
      <div class="setting-card stagger-item">
        <div class="card-label-row">
          <h3 class="card-label">🌈 主题色</h3>
        </div>
        <div class="color-presets">
          <div
            v-for="c in colorPresets"
            :key="c.value"
            class="color-item"
            :class="{ active: form.theme_color === c.value }"
            :style="{ background: c.value }"
            @click="form.theme_color = c.value"
          >
            <Transition name="check-pop">
              <span v-if="form.theme_color === c.value" class="color-check">✓</span>
            </Transition>
          </div>
        </div>
      </div>

      <!-- 预览效果（独立组件） -->
      <ArticleDisplay
        :backgroundValue="form.background_value"
        :fontFamily="form.font_family"
        :fontSize="form.font_size"
        :themeColor="form.theme_color"
      />

      <button
        class="save-btn"
        :class="{ 'is-saving': saving }"
        :disabled="saving"
        @click="handleSave"
      >
        <span v-if="saving" class="save-spinner"></span>
        <span>{{ saving ? '保存中...' : '保存设置' }}</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useSettingStore } from '@/store/setting'
import toast from '@/utils/toast'
import BackgroundSetting from '@/components/BackgroundSetting.vue'
import FontSetting from '@/components/FontSetting.vue'
import ArticleDisplay from '@/components/ArticleDisplay.vue'

const settingStore = useSettingStore()
const saving = ref(false)

const form = reactive({
  background_type: 'preset',
  background_value: 'default',
  font_family: 'Noto Serif SC',
  font_size: 16,
  theme_color: '#8B4513',
})

const colorPresets = [
  { value: '#8B4513', label: '檀木棕' },
  { value: '#2E5E4E', label: '青竹绿' },
  { value: '#4A3B6B', label: '紫檀色' },
  { value: '#8B0000', label: '朱砂红' },
  { value: '#2C1810', label: '墨色' },
  { value: '#5B7E91', label: '青瓷蓝' },
]

onMounted(() => {
  const s = settingStore.settings
  Object.assign(form, s)
})

function onFormUpdate(newVal) {
  Object.assign(form, newVal)
}

async function handleSave() {
  saving.value = true
  try {
    await settingStore.saveSettings({ ...form })
    toast.success('设置已保存')
  } catch (e) { /* interceptor */ }
  finally { saving.value = false }
}
</script>

<style lang="scss" scoped>
.setting-page {
  height: 100%;
  overflow-y: auto;
  padding: $space-xl 48px;
}
.page-header { margin-bottom: 28px; }
.page-title {
  font-family: $font-serif;
  font-size: 26px;
  color: $text-primary;
  font-weight: 600;
  margin-bottom: 4px;
  letter-spacing: 1px;
}
.page-desc {
  font-family: $font-sans;
  font-size: 13px;
  color: $text-muted;
}
.setting-sections { max-width: 660px; }
.setting-card {
  background: $bg-card;
  border: 1px solid $border-light;
  border-radius: 14px;
  padding: 24px;
  margin-bottom: 14px;
  transition: all $transition-normal;
  &:hover { box-shadow: 0 2px 12px rgba(44, 24, 16, 0.04); }
}
.card-label-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 18px;
}
.card-label {
  font-family: $font-serif;
  font-size: 16px;
  color: $text-primary;
  font-weight: 500;
}
.color-presets { display: flex; gap: 10px; }
.color-item {
  width: 38px;
  height: 38px;
  border-radius: $radius-full;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  border: 2.5px solid transparent;
  position: relative;
  &.active {
    border-color: white;
    box-shadow: 0 0 0 2.5px currentColor, 0 2px 8px rgba(0,0,0,0.1);
    transform: scale(1.1);
  }
  &:hover:not(.active) {
    transform: scale(1.12);
    box-shadow: 0 3px 10px rgba(0,0,0,0.12);
  }
}
.color-check {
  color: white;
  font-size: 14px;
  font-weight: 700;
  text-shadow: 0 1px 2px rgba(0,0,0,0.3);
}
.check-pop-enter-active { animation: checkPop 0.3s cubic-bezier(0.22, 1, 0.36, 1); }
.check-pop-leave-active { animation: checkPop 0.15s ease reverse; }
@keyframes checkPop {
  from { opacity: 0; transform: scale(0); }
  50% { transform: scale(1.3); }
  to { opacity: 1; transform: scale(1); }
}
.save-btn {
  width: 100%;
  height: 48px;
  border-radius: 12px;
  border: none;
  background: linear-gradient(135deg, var(--theme-color, $color-primary), var(--theme-color-light, $color-primary-light));
  color: white;
  font-family: $font-sans;
  font-size: 15px;
  font-weight: 500;
  letter-spacing: 3px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  position: relative;
  overflow: hidden;
  &::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.1), transparent);
    opacity: 0;
    transition: opacity 0.2s;
  }
  &:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(139, 69, 19, 0.25);
    &::after { opacity: 1; }
  }
  &:active:not(:disabled) { transform: translateY(0) scale(0.99); }
  &.is-saving { opacity: 0.8; cursor: wait; }
}
.save-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
</style>
