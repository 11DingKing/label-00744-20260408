<template>
  <div class="app-container" :style="appStyle">
    <router-view />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useSettingStore } from '@/store/setting'

const settingStore = useSettingStore()

const appStyle = computed(() => {
  const s = settingStore.settings
  const styles = {
    fontFamily: s.font_family || "'Noto Serif SC', serif",
    fontSize: `${s.font_size || 16}px`,
  }
  if (s.background_type === 'custom' && s.background_value) {
    styles.backgroundImage = `url(${s.background_value})`
    styles.backgroundSize = 'cover'
    styles.backgroundAttachment = 'fixed'
  }
  return styles
})
</script>

<style lang="scss">
.app-container {
  min-height: 100vh;
  background-color: $bg-primary;
  transition: all 0.3s ease;
}
</style>
