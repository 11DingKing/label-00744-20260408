<template>
  <div class="message-item" :class="msg.role">
    <div class="message-avatar" :class="msg.role">
      <span>{{ msg.role === 'user' ? '我' : '般' }}</span>
    </div>
    <div class="message-content">
      <div class="message-bubble" v-html="renderedContent"></div>
      <div class="message-meta" v-if="msg.meta">
        <span v-if="msg.meta.style_match_score !== undefined" class="meta-tag meta-tag--match">
          <span class="meta-dot meta-dot--match"></span>
          风格匹配度 {{ (msg.meta.style_match_score * 100).toFixed(1) }}%
        </span>
        <span v-if="msg.meta.similarity_score !== undefined" class="meta-tag">
          <span class="meta-dot meta-dot--sim"></span>
          相似度 {{ (msg.meta.similarity_score * 100).toFixed(1) }}%
        </span>
        <span v-if="msg.meta.style_used" class="meta-tag">
          <span class="meta-dot meta-dot--style"></span>
          {{ msg.meta.style_used }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({ html: false, breaks: true })

const props = defineProps({
  msg: { type: Object, required: true },
})

const renderedContent = computed(() => md.render(props.msg.content || ''))
</script>

<style lang="scss" scoped>
.message-item {
  display: flex;
  gap: 14px;
  margin-bottom: 24px;

  &.user {
    flex-direction: row-reverse;
    .message-bubble {
      background: linear-gradient(135deg, var(--theme-color, $color-primary), var(--theme-color-light, $color-primary-light));
      color: white;
      border-radius: 16px 4px 16px 16px;
      box-shadow: 0 3px 12px rgba(139, 69, 19, 0.15);
    }
  }

  &.assistant {
    .message-bubble {
      background: $bg-card;
      border: 1px solid $border-light;
      border-radius: 4px 16px 16px 16px;
      box-shadow: 0 2px 8px rgba(44, 24, 16, 0.04);
    }
  }
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: $font-serif;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;

  &.user {
    background: var(--theme-color, $color-primary);
    color: white;
    box-shadow: 0 2px 6px rgba(139, 69, 19, 0.2);
  }
  &.assistant {
    background: linear-gradient(135deg, $color-accent, $color-gold);
    color: $color-primary-dark;
    box-shadow: 0 2px 6px rgba(212, 165, 116, 0.25);
  }
}

.message-content {
  max-width: 72%;
  min-width: 100px;
}

.message-bubble {
  padding: 14px 20px;
  font-family: var(--app-font-family, $font-serif);
  font-size: var(--app-font-size, 14px);
  line-height: 1.85;

  :deep(h1), :deep(h2), :deep(h3) {
    font-family: $font-serif;
    margin: 16px 0 8px;
    color: $color-primary-dark;
  }
  :deep(p) { margin-bottom: 8px; }
  :deep(p:last-child) { margin-bottom: 0; }
  :deep(blockquote) {
    border-left: 3px solid $color-accent;
    padding-left: 14px;
    margin: 12px 0;
    color: $text-secondary;
    font-style: italic;
  }
}

.message-meta {
  display: flex;
  gap: 8px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.meta-tag {
  font-family: $font-sans;
  font-size: 11px;
  color: $text-muted;
  background: $bg-secondary;
  padding: 3px 10px;
  border-radius: $radius-full;
  display: flex;
  align-items: center;
  gap: 5px;
}

.meta-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  &--sim { background: #66BB6A; }
  &--style { background: $color-accent; }
  &--match { background: #FF8F00; }
}

.meta-tag--match {
  background: rgba(255, 143, 0, 0.08);
  color: #E65100;
  font-weight: 500;
}
</style>
