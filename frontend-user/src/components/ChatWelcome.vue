<template>
  <div class="welcome-section">
    <div class="welcome-icon">
      <div class="welcome-ring welcome-ring--1"></div>
      <div class="welcome-ring welcome-ring--2"></div>
      <div class="welcome-ring welcome-ring--3"></div>
      <span class="welcome-symbol">☸</span>
    </div>
    <h2 class="welcome-title">般若文生</h2>
    <p class="welcome-desc">以大语言模型之力，生成契合佛学义理的文章</p>
    <p class="welcome-sub">选择一个主题开始，或输入你感兴趣的佛学话题</p>
    <div class="welcome-hints">
      <div
        v-for="hint in hints"
        :key="hint.topic"
        class="hint-card stagger-item"
        @click="$emit('select', hint)"
      >
        <span class="hint-icon">{{ hint.icon }}</span>
        <div class="hint-text">
          <p class="hint-topic">{{ hint.topic }}</p>
          <p class="hint-desc">{{ hint.desc }}</p>
        </div>
        <span class="hint-arrow">→</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineEmits(['select'])

const hints = [
  { icon: '📿', topic: '论《心经》中的空性智慧', desc: '探讨般若波罗蜜多心经的核心义理' },
  { icon: '🪷', topic: '禅宗六祖慧能的顿悟法门', desc: '从《坛经》看南宗禅的修行方法' },
  { icon: '☸️', topic: '因果业力与现代生活', desc: '佛教因果观在当代社会的启示' },
  { icon: '🏔️', topic: '净土宗念佛法门浅析', desc: '阿弥陀佛信仰的理论与实践' },
]
</script>

<style lang="scss" scoped>
.welcome-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 62vh;
  animation: welcomeFade 0.8s cubic-bezier(0.22, 1, 0.36, 1);
}

@keyframes welcomeFade {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

.welcome-icon {
  width: 88px;
  height: 88px;
  margin-bottom: $space-lg;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.welcome-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid;

  &--1 {
    inset: 0;
    border-color: rgba(139, 69, 19, 0.08);
    animation: ringPulse 4s ease-in-out infinite;
  }
  &--2 {
    inset: 10px;
    border-color: rgba(212, 165, 116, 0.12);
    animation: ringPulse 4s ease-in-out infinite 0.5s;
  }
  &--3 {
    inset: 20px;
    border-color: rgba(200, 169, 110, 0.15);
    animation: ringPulse 4s ease-in-out infinite 1s;
  }
}

@keyframes ringPulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.06); opacity: 0.6; }
}

.welcome-symbol {
  font-size: 32px;
  color: var(--theme-color, $color-primary);
  position: relative;
  z-index: 1;
}

.welcome-title {
  font-family: var(--app-font-family, $font-serif);
  font-size: 34px;
  font-weight: 600;
  color: var(--theme-color, $color-primary);
  letter-spacing: 8px;
  margin-bottom: 8px;
}

.welcome-desc {
  font-family: $font-sans;
  font-size: 14px;
  color: $text-secondary;
  letter-spacing: 1px;
  margin-bottom: 4px;
}

.welcome-sub {
  font-family: $font-sans;
  font-size: 12.5px;
  color: $text-muted;
  margin-bottom: 32px;
}

.welcome-hints {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  max-width: 580px;
  width: 100%;
}

.hint-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 18px;
  background: $bg-card;
  border: 1px solid $border-light;
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);

  &:hover {
    border-color: rgba($color-primary, 0.25);
    box-shadow: 0 4px 20px rgba(44, 24, 16, 0.06);
    transform: translateY(-3px);
    .hint-arrow {
      opacity: 1;
      transform: translateX(0);
    }
  }
}

.hint-icon {
  font-size: 26px;
  line-height: 1;
  flex-shrink: 0;
}

.hint-text { flex: 1; }

.hint-topic {
  font-family: var(--app-font-family, $font-serif);
  font-size: 13.5px;
  color: $text-primary;
  font-weight: 500;
  margin-bottom: 3px;
}

.hint-desc {
  font-family: $font-sans;
  font-size: 11.5px;
  color: $text-muted;
  line-height: 1.4;
}

.hint-arrow {
  font-size: 14px;
  color: var(--theme-color, $color-primary);
  opacity: 0;
  transform: translateX(-4px);
  transition: all 0.25s ease;
  flex-shrink: 0;
}
</style>
