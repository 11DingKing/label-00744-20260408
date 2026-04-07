<template>
  <div class="setting-card stagger-item">
    <div class="card-label-row">
      <h3 class="card-label">🎨 背景设置</h3>
      <span class="card-hint">选择预设或上传自定义背景</span>
    </div>
    <div class="bg-presets">
      <div
        v-for="bg in bgPresets"
        :key="bg.value"
        class="bg-preset-item"
        :class="{ active: modelValue.background_type === 'preset' && modelValue.background_value === bg.value, 'is-dark': bg.dark }"
        :style="{ background: bg.color }"
        @click="selectPreset(bg)"
      >
        <span class="bg-check" v-if="modelValue.background_type === 'preset' && modelValue.background_value === bg.value">✓</span>
        <span class="bg-name">{{ bg.label }}</span>
      </div>

      <!-- 已上传的自定义背景 -->
      <div
        v-if="customBgUrl"
        class="bg-preset-item bg-custom-item"
        :class="{ active: modelValue.background_type === 'custom' }"
        :style="{ backgroundImage: `url(${customBgUrl})`, backgroundSize: 'cover', backgroundPosition: 'center' }"
        @click="selectCustom"
      >
        <span class="bg-check" v-if="modelValue.background_type === 'custom'">✓</span>
        <span class="bg-delete" @click.stop="deleteCustom" title="删除">×</span>
        <span class="bg-name bg-name--custom">自定义</span>
      </div>
    </div>
    <div class="upload-section">
      <el-upload
        :show-file-list="false"
        :before-upload="handleUpload"
        accept="image/jpeg,image/png,image/webp"
      >
        <button class="upload-btn">
          <span class="upload-icon">+</span>
          上传自定义背景
        </button>
      </el-upload>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { uploadBackground } from '@/api/settingApi'
import toast from '@/utils/toast'

const props = defineProps({
  modelValue: { type: Object, required: true },
})
const emit = defineEmits(['update:modelValue'])

const bgPresets = [
  { value: 'default', label: '宣纸', color: '#F5F0E8', dark: false },
  { value: 'bamboo', label: '竹青', color: '#E8EDE5', dark: false },
  { value: 'ink', label: '墨韵', color: '#2C1810', dark: true },
  { value: 'cloud', label: '云白', color: '#F8F8F8', dark: false },
  { value: 'lotus', label: '莲粉', color: '#F5E6E0', dark: false },
]

// 独立存储自定义背景URL，不随切换预设而丢失
const customBgUrl = ref(null)

// 初始化时如果当前是自定义背景，记住URL
watch(() => props.modelValue.background_value, (val) => {
  if (props.modelValue.background_type === 'custom' && val) {
    customBgUrl.value = val
  }
}, { immediate: true })

function selectPreset(bg) {
  emit('update:modelValue', { ...props.modelValue, background_type: 'preset', background_value: bg.value })
}

function selectCustom() {
  if (customBgUrl.value) {
    emit('update:modelValue', { ...props.modelValue, background_type: 'custom', background_value: customBgUrl.value })
  }
}

function deleteCustom() {
  customBgUrl.value = null
  emit('update:modelValue', { ...props.modelValue, background_type: 'preset', background_value: 'default' })
  toast.success('已恢复默认背景')
}

async function handleUpload(file) {
  const formData = new FormData()
  formData.append('file', file)
  try {
    const res = await uploadBackground(formData)
    const url = res.data?.url || ''
    customBgUrl.value = url
    emit('update:modelValue', { ...props.modelValue, background_type: 'custom', background_value: url })
    toast.success('背景上传成功')
  } catch (e) { /* interceptor */ }
  return false
}
</script>

<style lang="scss" scoped>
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
.card-hint {
  font-family: $font-sans;
  font-size: 12px;
  color: $text-muted;
}
.bg-presets {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}
.bg-preset-item {
  width: 88px;
  height: 60px;
  border-radius: 10px;
  border: 2px solid transparent;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  padding-bottom: 6px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  position: relative;
  overflow: hidden;
  &.active {
    border-color: $color-primary;
    box-shadow: 0 0 0 3px rgba(139, 69, 19, 0.12);
  }
  &:hover {
    transform: scale(1.06);
    box-shadow: 0 4px 12px rgba(44, 24, 16, 0.08);
  }
}
.bg-check {
  position: absolute;
  top: 4px;
  right: 6px;
  font-size: 10px;
  color: $color-primary;
  font-weight: 700;
}
.bg-name {
  font-family: $font-sans;
  font-size: 11px;
  color: $text-secondary;
  text-shadow: 0 1px 3px rgba(255,255,255,0.9);
  position: relative;
  z-index: 1;
}
.bg-name--custom {
  color: #fff;
  text-shadow: 0 1px 4px rgba(0,0,0,0.6);
}
.bg-preset-item.is-dark {
  .bg-name {
    color: rgba(255, 255, 255, 0.85);
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.5);
  }
  .bg-check {
    color: $color-accent;
  }
}
.bg-custom-item {
  .bg-check {
    color: #fff;
    text-shadow: 0 1px 3px rgba(0,0,0,0.5);
  }
}
.bg-delete {
  position: absolute;
  top: 2px;
  left: 6px;
  font-size: 14px;
  color: rgba(255,255,255,0.8);
  font-weight: 700;
  cursor: pointer;
  text-shadow: 0 1px 3px rgba(0,0,0,0.5);
  z-index: 2;
  line-height: 1;
  opacity: 0;
  transition: opacity $transition-normal;
  &:hover { color: #ff6b6b; }
}
.bg-custom-item:hover .bg-delete {
  opacity: 1;
}
.upload-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: 1px dashed $border-color;
  border-radius: 10px;
  background: transparent;
  font-family: $font-sans;
  font-size: 13px;
  color: $text-secondary;
  cursor: pointer;
  transition: all $transition-normal;
  &:hover {
    border-color: $color-primary;
    color: $color-primary;
    background: rgba($color-primary, 0.02);
  }
}
.upload-icon {
  font-size: 16px;
  font-weight: 300;
}
</style>
