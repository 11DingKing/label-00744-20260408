<template>
  <div class="setting-card stagger-item">
    <div class="card-label-row">
      <h3 class="card-label">✏️ 字体设置</h3>
    </div>
    <div class="font-options">
      <div class="option-row">
        <span class="option-label">字体</span>
        <el-select :modelValue="modelValue.font_family" @update:modelValue="updateField('font_family', $event)" size="small" class="font-select" popper-class="font-select-popper">
          <el-option v-for="f in fontOptions" :key="f.value" :label="f.label" :value="f.value" :style="{ fontFamily: f.value }" />
        </el-select>
      </div>
      <div class="option-row">
        <span class="option-label">字号</span>
        <el-slider
          :modelValue="modelValue.font_size"
          @update:modelValue="updateField('font_size', $event)"
          :min="12" :max="24" :step="1" :show-tooltip="true" class="font-slider"
        />
        <span class="size-value">{{ modelValue.font_size }}px</span>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  modelValue: { type: Object, required: true },
})
const emit = defineEmits(['update:modelValue'])

const fontOptions = [
  { value: 'Noto Serif SC', label: '思源宋体' },
  { value: 'Noto Sans SC', label: '思源黑体' },
  { value: 'LXGW WenKai', label: '霞鹜文楷' },
  { value: 'serif', label: '系统衬线' },
  { value: 'sans-serif', label: '系统无衬线' },
]

function updateField(field, value) {
  emit('update:modelValue', { ...props.modelValue, [field]: value })
}
</script>

<style lang="scss" scoped>
.setting-card {
  background: $bg-card; border: 1px solid $border-light; border-radius: 14px;
  padding: 24px; margin-bottom: 14px; transition: all $transition-normal;
  &:hover { box-shadow: 0 2px 12px rgba(44, 24, 16, 0.04); }
}
.card-label-row { display: flex; align-items: baseline; gap: 10px; margin-bottom: 18px; }
.card-label { font-family: $font-serif; font-size: 16px; color: $text-primary; font-weight: 500; }
.font-options { display: flex; flex-direction: column; gap: 16px; }
.option-row { display: flex; align-items: center; gap: 14px; }
.option-label { font-family: $font-sans; font-size: 13.5px; color: $text-secondary; width: 36px; flex-shrink: 0; }
.font-select {
  width: 200px;
  :deep(.el-input__wrapper) { border-radius: 10px; }
}
.font-slider {
  flex: 1;
  :deep(.el-slider__runway) { height: 4px; border-radius: 2px; }
  :deep(.el-slider__bar) { height: 4px; border-radius: 2px; }
  :deep(.el-slider__button) { width: 16px; height: 16px; border: 2px solid $color-primary; }
}
.size-value { font-family: $font-sans; font-size: 12.5px; color: $text-muted; width: 38px; text-align: right; flex-shrink: 0; }
</style>
