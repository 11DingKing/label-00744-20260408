<template>
  <div class="setting-card preview-card stagger-item" :style="previewStyle">
    <div class="preview-label">预览效果</div>
    <h3 class="preview-title" :style="{ fontFamily: fontFamily, fontSize: (fontSize + 2) + 'px', color: themeColor }">
      菩提本无树
    </h3>
    <p class="preview-text" :style="{ fontFamily: fontFamily, fontSize: fontSize + 'px' }">
      菩提本无树，明镜亦非台。本来无一物，何处惹尘埃。——六祖慧能
    </p>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  backgroundValue: { type: String, default: 'default' },
  fontFamily: { type: String, default: 'Noto Serif SC' },
  fontSize: { type: Number, default: 16 },
  themeColor: { type: String, default: '#8B4513' },
})

const bgPresets = [
  { value: 'default', color: '#F5F0E8' },
  { value: 'bamboo', color: '#E8EDE5' },
  { value: 'ink', color: '#2C1810' },
  { value: 'cloud', color: '#F8F8F8' },
  { value: 'lotus', color: '#F5E6E0' },
]

const previewStyle = computed(() => {
  const bg = bgPresets.find(b => b.value === props.backgroundValue)
  return {
    background: bg?.color || '#F5F0E8',
    color: props.backgroundValue === 'ink' ? '#F5F0E8' : '#2C1810',
  }
})
</script>

<style lang="scss" scoped>
.setting-card {
  background: $bg-card; border: 1px solid $border-light; border-radius: 14px;
  padding: 24px; margin-bottom: 14px; transition: all $transition-normal;
  &:hover { box-shadow: 0 2px 12px rgba(44, 24, 16, 0.04); }
}
.preview-card {
  padding: 28px; transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
  position: relative; overflow: hidden;
  &::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, $color-accent, $color-gold, $color-accent); opacity: 0.5;
  }
}
.preview-label { font-family: $font-sans; font-size: 11px; color: inherit; opacity: 0.45; text-transform: uppercase; letter-spacing: 3px; margin-bottom: 14px; }
.preview-title { margin-bottom: 10px; font-weight: 600; letter-spacing: 2px; }
.preview-text { line-height: 2; opacity: 0.75; }
</style>
