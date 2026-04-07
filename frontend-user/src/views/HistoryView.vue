<template>
  <div class="history-page">
    <div class="page-header animate-fade-in">
      <div class="header-left">
        <h2 class="page-title">历史记录</h2>
        <p class="page-desc">查看已生成的佛学文章</p>
      </div>
      <div class="header-right" v-if="total > 0">
        <span class="total-badge">共 {{ total }} 篇</span>
      </div>
    </div>

    <div class="history-list" v-loading="loading" element-loading-text="加载中...">
      <div
        v-for="(item, idx) in list"
        :key="item.id"
        class="history-card stagger-item"
        @click="showDetail(item)"
      >
        <div class="card-header">
          <h3 class="card-title">{{ item.topic }}</h3>
          <span
            class="card-delete"
            @click.stop="handleDelete(item.id)"
          >删除</span>
        </div>
        <p class="card-preview">{{ getPreview(item.generated_content) }}</p>
        <div class="card-footer">
          <span class="card-date">{{ formatDateCN(item.created_at) }}</span>
          <span class="card-style" v-if="item.style_used">{{ item.style_used }}</span>
        </div>
      </div>

      <div v-if="!loading && list.length === 0" class="empty-state">
        <div class="empty-icon">📜</div>
        <p class="empty-title">暂无历史记录</p>
        <p class="empty-desc">生成的佛学文章将在此处展示</p>
      </div>
    </div>

    <div class="pagination-wrap" v-if="total > pageSize">
      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchList"
      />
    </div>

    <!-- 详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      :title="currentItem?.topic"
      width="720px"
      top="6vh"
      destroy-on-close
    >
      <div class="detail-content" v-html="renderContent(currentItem?.generated_content)" />
      <div class="detail-meta">
        <span class="detail-meta-item" v-if="currentItem?.created_at">
          📅 {{ formatDateCN(currentItem.created_at) }}
        </span>
        <span class="detail-meta-item" v-if="currentItem?.style_used">
          🎨 {{ currentItem.style_used }}
        </span>
        <span class="detail-meta-item" v-if="currentItem?.source_urls">
          🔗 {{ currentItem.source_urls }}
        </span>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getHistoryList, deleteHistory } from '@/api/historyApi'
import { formatDateCN } from '@/utils/format'
import toast from '@/utils/toast'
import confirm from '@/utils/confirm'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({ html: false, breaks: true })

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 12
const detailVisible = ref(false)
const currentItem = ref(null)

onMounted(() => fetchList())

async function fetchList() {
  loading.value = true
  try {
    const res = await getHistoryList({ page: page.value, size: pageSize })
    list.value = res.items
    total.value = res.total
  } catch (e) { /* interceptor */ }
  finally { loading.value = false }
}

function getPreview(content) {
  if (!content) return ''
  const plain = content.replace(/[#*`>\-\[\]()]/g, '').trim()
  return plain.length > 120 ? plain.substring(0, 120) + '...' : plain
}

function showDetail(item) {
  currentItem.value = item
  detailVisible.value = true
}

function renderContent(content) {
  return md.render(content || '')
}

async function handleDelete(id) {
  try {
    await confirm({
      title: '删除确认',
      message: '此操作将永久删除该历史记录，是否继续？',
      type: 'danger',
      confirmText: '删除',
      cancelText: '保留',
    })
    await deleteHistory(id)
    toast.success('记录已删除')
    await fetchList()
  } catch { /* cancelled */ }
}
</script>

<style lang="scss" scoped>
.history-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: $space-xl 48px;
  overflow-y: auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: $space-lg;
}

.page-title {
  font-family: var(--app-font-family, $font-serif);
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

.total-badge {
  font-family: $font-sans;
  font-size: 12px;
  color: $text-muted;
  background: $bg-secondary;
  padding: 4px 14px;
  border-radius: $radius-full;
  border: 1px solid $border-light;
}

.history-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 14px;
  align-content: start;
}

.history-card {
  background: $bg-card;
  border: 1px solid $border-light;
  border-radius: 14px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  position: relative;
  align-self: start;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 20px;
    right: 20px;
    height: 2px;
    background: linear-gradient(90deg, transparent, $color-accent, transparent);
    opacity: 0;
    transition: opacity 0.3s;
    border-radius: 0 0 2px 2px;
  }

  &:hover {
    border-color: rgba($color-primary, 0.2);
    box-shadow: 0 6px 24px rgba(44, 24, 16, 0.07);
    transform: translateY(-3px);

    &::before { opacity: 1; }

    .card-delete { opacity: 1; }
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
  gap: 8px;
}

.card-title {
  font-family: var(--app-font-family, $font-serif);
  font-size: 15px;
  color: $text-primary;
  font-weight: 500;
  flex: 1;
  line-height: 1.5;
}

.card-delete {
  font-family: $font-sans;
  font-size: 12px;
  color: $text-muted;
  cursor: pointer;
  opacity: 0;
  transition: all $transition-normal;
  flex-shrink: 0;
  padding: 2px 0;

  &:hover {
    color: #B71C1C;
  }
}

.card-preview {
  font-family: var(--app-font-family, $font-sans);
  font-size: var(--app-font-size, 12.5px);
  color: $text-secondary;
  line-height: 1.7;
  margin-bottom: 14px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
}

.card-date {
  font-family: $font-sans;
  font-size: 11px;
  color: $text-muted;
}

.card-style {
  font-family: $font-sans;
  font-size: 10.5px;
  color: var(--theme-color, $color-primary);
  background: rgba($color-primary, 0.06);
  padding: 2px 8px;
  border-radius: $radius-full;
  border: 1px solid rgba($color-primary, 0.1);
}

// ===== Empty State =====
.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
  animation: fadeIn 0.5s ease;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.6;
}

.empty-title {
  font-family: $font-serif;
  font-size: 16px;
  color: $text-secondary;
  margin-bottom: 6px;
}

.empty-desc {
  font-family: $font-sans;
  font-size: 13px;
  color: $text-muted;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

// ===== Pagination =====
.pagination-wrap {
  display: flex;
  justify-content: center;
  padding: 24px 0 8px;
}

// ===== Detail Dialog =====
.detail-content {
  font-family: var(--app-font-family, $font-serif);
  font-size: var(--app-font-size, 15px);
  line-height: 2;
  color: $text-primary;
  max-height: 58vh;
  overflow-y: auto;
  padding-right: 8px;

  :deep(h1), :deep(h2), :deep(h3) {
    margin: 18px 0 10px;
    color: $color-primary-dark;
    font-weight: 600;
  }

  :deep(blockquote) {
    border-left: 3px solid $color-accent;
    padding-left: 16px;
    margin: 14px 0;
    color: $text-secondary;
    font-style: italic;
  }

  :deep(p) {
    margin-bottom: 10px;
  }
}

.detail-meta {
  display: flex;
  gap: 16px;
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid $border-light;
  flex-wrap: wrap;
}

.detail-meta-item {
  font-family: $font-sans;
  font-size: 12px;
  color: $text-muted;
}
</style>
