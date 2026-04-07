import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { getSetting, updateSetting } from '@/api/settingApi'

// 背景预设映射
const BG_PRESETS = {
  default: '#F5F0E8',
  bamboo: '#E8EDE5',
  ink: '#2C1810',
  cloud: '#F8F8F8',
  lotus: '#F5E6E0',
}

function hexToRgb(hex) {
  const r = parseInt(hex.slice(1, 3), 16)
  const g = parseInt(hex.slice(3, 5), 16)
  const b = parseInt(hex.slice(5, 7), 16)
  return { r, g, b }
}

function lighten(hex, amount) {
  const { r, g, b } = hexToRgb(hex)
  const lr = Math.min(255, Math.round(r + (255 - r) * amount))
  const lg = Math.min(255, Math.round(g + (255 - g) * amount))
  const lb = Math.min(255, Math.round(b + (255 - b) * amount))
  return `#${lr.toString(16).padStart(2,'0')}${lg.toString(16).padStart(2,'0')}${lb.toString(16).padStart(2,'0')}`
}

function darken(hex, amount) {
  const { r, g, b } = hexToRgb(hex)
  const dr = Math.round(r * (1 - amount))
  const dg = Math.round(g * (1 - amount))
  const db = Math.round(b * (1 - amount))
  return `#${dr.toString(16).padStart(2,'0')}${dg.toString(16).padStart(2,'0')}${db.toString(16).padStart(2,'0')}`
}

function applyAllSettings(s) {
  const root = document.documentElement

  // 主题色
  if (s.theme_color) {
    const c = s.theme_color
    root.style.setProperty('--el-color-primary', c)
    root.style.setProperty('--el-color-primary-light-3', lighten(c, 0.3))
    root.style.setProperty('--el-color-primary-light-5', lighten(c, 0.5))
    root.style.setProperty('--el-color-primary-light-7', lighten(c, 0.7))
    root.style.setProperty('--el-color-primary-light-9', lighten(c, 0.9))
    root.style.setProperty('--el-color-primary-dark-2', darken(c, 0.2))
    root.style.setProperty('--theme-color', c)
    root.style.setProperty('--theme-color-light', lighten(c, 0.3))
    root.style.setProperty('--theme-color-accent', lighten(c, 0.5))
  }

  // 背景
  if (s.background_type === 'custom' && s.background_value) {
    root.style.setProperty('--app-bg', `url(${s.background_value}) center/cover no-repeat fixed`)
    root.style.setProperty('--app-bg-color', 'transparent')
  } else {
    const bgColor = BG_PRESETS[s.background_value] || BG_PRESETS.default
    root.style.setProperty('--app-bg', 'none')
    root.style.setProperty('--app-bg-color', bgColor)
  }

  // 判断深色背景
  const isDark = s.background_type === 'preset' && s.background_value === 'ink'
  root.style.setProperty('--app-text-color', isDark ? '#F5F0E8' : '#2C1810')
  root.style.setProperty('--app-text-secondary', isDark ? '#C8B8A8' : '#6B5B4F')

  // 字体
  if (s.font_family) {
    root.style.setProperty('--app-font-family', s.font_family)
  }
  if (s.font_size) {
    root.style.setProperty('--app-font-size', s.font_size + 'px')
  }
}

export const useSettingStore = defineStore('setting', () => {
  const settings = ref({
    background_type: 'preset',
    background_value: 'default',
    font_family: 'Noto Serif SC',
    font_size: 16,
    theme_color: '#8B4513',
  })

  watch(settings, (s) => {
    applyAllSettings(s)
  }, { deep: true, immediate: true })

  async function fetchSettings() {
    try {
      const res = await getSetting()
      settings.value = res
    } catch (e) {
      // 使用默认值
    }
  }

  async function saveSettings(data) {
    await updateSetting(data)
    settings.value = { ...settings.value, ...data }
  }

  return { settings, fetchSettings, saveSettings }
})
