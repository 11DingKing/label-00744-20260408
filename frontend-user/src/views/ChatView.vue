<template>
  <div class="chat-page">
    <div class="chat-body" ref="chatBodyRef">
      <!-- 欢迎词（独立组件） -->
      <ChatWelcome v-if="messages.length === 0" @select="fillHint" />

      <!-- 消息列表（独立组件） -->
      <TransitionGroup name="msg-list" tag="div">
        <ChatMessage v-for="msg in messages" :key="msg.id" :msg="msg" />
      </TransitionGroup>

      <!-- 生成中 -->
      <Transition name="msg-list">
        <div v-if="generating" class="message-item assistant">
          <div class="message-avatar assistant"><span>般</span></div>
          <div class="message-content">
            <div class="message-bubble loading-bubble">
              <div class="typing-indicator">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
              </div>
              <span class="typing-text">正在撰写中...</span>
            </div>
          </div>
        </div>
      </Transition>
    </div>

    <!-- 输入区域 -->
    <div class="chat-input-area">
      <div class="input-options">
        <div class="option-group">
          <el-input
            v-model="sourceUrl"
            placeholder="参考网站URL（选填）"
            size="small"
            class="url-input"
            clearable
          >
            <template #prefix>
              <el-icon><Link /></el-icon>
            </template>
          </el-input>
          <el-select
            v-model="selectedStyle"
            placeholder="选择风格"
            size="small"
            class="style-select"
            clearable
          >
            <el-option
              v-for="s in styles"
              :key="s.id"
              :label="s.style_name"
              :value="s.id"
            />
          </el-select>
        </div>
      </div>
      <div class="input-row">
        <div class="input-wrap">
          <el-input
            v-model="topic"
            placeholder="输入佛学文章主题，如：论《心经》中的空性智慧..."
            size="large"
            class="topic-input"
            @keyup.enter="handleGenerate"
            :disabled="generating"
          />
          <span class="input-char-count" v-if="topic.length > 0">{{ topic.length }}/256</span>
        </div>
        <button
          class="send-btn"
          :class="{ 'is-loading': generating, 'is-disabled': !topic.trim() }"
          :disabled="!topic.trim() || generating"
          @click="handleGenerate"
        >
          <span v-if="generating" class="send-spinner"></span>
          <span v-else class="send-icon">↑</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { Link } from '@element-plus/icons-vue'
import { generateArticle, getStyles } from '@/api/articleApi'
import toast from '@/utils/toast'
import ChatWelcome from '@/components/ChatWelcome.vue'
import ChatMessage from '@/components/ChatMessage.vue'

let msgIdCounter = 0

const chatBodyRef = ref(null)
const topic = ref('')
const sourceUrl = ref('')
const selectedStyle = ref(null)
const generating = ref(false)
const messages = ref([])
const styles = ref([])

onMounted(async () => {
  try {
    const res = await getStyles()
    styles.value = res
  } catch (e) { /* silent */ }
})

function fillHint(hint) {
  topic.value = hint.topic
}

async function scrollToBottom() {
  await nextTick()
  if (chatBodyRef.value) {
    chatBodyRef.value.scrollTo({ top: chatBodyRef.value.scrollHeight, behavior: 'smooth' })
  }
}

async function handleGenerate() {
  if (!topic.value.trim() || generating.value) return

  const userTopic = topic.value.trim()
  const urls = sourceUrl.value.trim() ? [sourceUrl.value.trim()] : []

  messages.value.push({ id: ++msgIdCounter, role: 'user', content: userTopic })
  topic.value = ''
  generating.value = true
  await scrollToBottom()

  try {
    const res = await generateArticle({
      topic: userTopic,
      source_urls: urls,
      style_id: selectedStyle.value || null,
    })
    messages.value.push({
      id: ++msgIdCounter,
      role: 'assistant',
      content: res.content,
      meta: { similarity_score: res.similarity_score, style_used: res.style_used, style_match_score: res.style_match_score },
    })
    toast.success('文章生成完成')
  } catch (e) {
    messages.value.push({
      id: ++msgIdCounter,
      role: 'assistant',
      content: '抱歉，文章生成遇到了问题，请稍后重试。',
    })
  } finally {
    generating.value = false
    await scrollToBottom()
  }
}
</script>

<style lang="scss" scoped>
.chat-page {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chat-body {
  flex: 1;
  overflow-y: auto;
  padding: $space-xl 48px;
}

// ===== Messages =====
.msg-list-enter-active {
  animation: msgIn 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}

.msg-list-leave-active {
  animation: msgOut 0.2s ease;
}

@keyframes msgIn {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes msgOut {
  from { opacity: 1; }
  to { opacity: 0; transform: translateY(-8px); }
}

.message-item {
  display: flex;
  gap: 14px;
  margin-bottom: 24px;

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
  font-size: 14px;
  line-height: 1.85;
}

// ===== Loading =====
.loading-bubble {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
}

.typing-indicator {
  display: flex;
  gap: 4px;
}

.typing-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: $color-accent;
  animation: typingBounce 1.4s ease-in-out infinite;

  &:nth-child(2) { animation-delay: 0.15s; }
  &:nth-child(3) { animation-delay: 0.3s; }
}

@keyframes typingBounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.35; }
  30% { transform: translateY(-6px); opacity: 1; }
}

.typing-text {
  font-family: $font-sans;
  font-size: 12.5px;
  color: $text-muted;
}

// ===== Input Area =====
.chat-input-area {
  padding: 14px 48px 20px;
  border-top: 1px solid rgba($border-light, 0.6);
}

.input-options { margin-bottom: 10px; }

.option-group {
  display: flex;
  gap: 8px;
}

.url-input {
  flex: 1;

  :deep(.el-input__wrapper) {
    border-radius: 10px;
    background: $bg-card;
    box-shadow: 0 0 0 1px $border-light;
    transition: all $transition-normal;

    &.is-focus {
      box-shadow: 0 0 0 1.5px $color-primary, 0 0 0 4px rgba(139, 69, 19, 0.06);
    }
  }
}

.style-select {
  width: 160px;

  :deep(.el-input__wrapper) {
    border-radius: 10px;
    background: $bg-card;
    box-shadow: 0 0 0 1px $border-light;
  }
}

.input-row {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}

.input-wrap {
  flex: 1;
  position: relative;
}

.topic-input {
  :deep(.el-input__wrapper) {
    border-radius: 14px;
    background: $bg-card;
    box-shadow: 0 2px 12px rgba(44, 24, 16, 0.04), 0 0 0 1px $border-light;
    padding: 6px 16px;
    transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);

    &:hover {
      box-shadow: 0 4px 16px rgba(44, 24, 16, 0.06), 0 0 0 1px rgba(139, 69, 19, 0.2);
    }

    &.is-focus {
      box-shadow: 0 4px 20px rgba(44, 24, 16, 0.08), 0 0 0 1.5px $color-primary;
    }
  }
}

.input-char-count {
  position: absolute;
  right: 14px;
  bottom: -18px;
  font-family: $font-sans;
  font-size: 11px;
  color: $text-muted;
}

.send-btn {
  width: 46px;
  height: 46px;
  border-radius: 14px;
  border: none;
  background: linear-gradient(135deg, var(--theme-color, $color-primary), var(--theme-color-light, $color-primary-light));
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  position: relative;
  overflow: hidden;

  &::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.12), transparent);
    opacity: 0;
    transition: opacity 0.2s;
  }

  &:hover:not(.is-disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(139, 69, 19, 0.3);
    &::after { opacity: 1; }
  }

  &:active:not(.is-disabled) {
    transform: scale(0.95);
  }

  &.is-disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  &.is-loading {
    opacity: 0.7;
    cursor: wait;
  }
}

.send-icon {
  font-size: 20px;
  font-weight: 700;
  line-height: 1;
}

.send-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
