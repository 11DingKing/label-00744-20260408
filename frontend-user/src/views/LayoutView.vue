<template>
  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-brand">
        <div class="brand-icon-sm">
          <span class="brand-char">般</span>
        </div>
        <span class="brand-name">般若文生</span>
      </div>

      <nav class="sidebar-nav">
        <router-link
          v-for="(item, idx) in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: $route.path === item.path }"
          :style="{ animationDelay: `${idx * 0.06}s` }"
        >
          <el-icon :size="18"><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
          <span v-if="$route.path === item.path" class="nav-active-dot"></span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="user-info" v-if="userStore.userInfo">
          <div class="user-avatar">{{ userStore.userInfo.nickname?.charAt(0) || '用' }}</div>
          <span class="user-name">{{ userStore.userInfo.nickname }}</span>
        </div>
        <button class="logout-btn" @click="handleLogout" title="退出登录">
          <el-icon :size="16"><SwitchButton /></el-icon>
        </button>
      </div>
    </aside>

    <main class="main-content">
      <router-view v-slot="{ Component }">
        <Transition name="page-fade" mode="out-in">
          <component :is="Component" />
        </Transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { SwitchButton } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { useSettingStore } from '@/store/setting'
import toast from '@/utils/toast'
import confirm from '@/utils/confirm'

const router = useRouter()
const userStore = useUserStore()
const settingStore = useSettingStore()

const navItems = [
  { path: '/chat', label: '文章生成', icon: 'ChatDotRound' },
  { path: '/history', label: '历史记录', icon: 'Clock' },
  { path: '/setting', label: '个性设置', icon: 'Setting' },
]

onMounted(async () => {
  try {
    await userStore.fetchUserInfo()
    await settingStore.fetchSettings()
  } catch (e) {
    // token 过期
  }
})

async function handleLogout() {
  try {
    await confirm({
      title: '退出登录',
      message: '确定要退出当前账号吗？',
      type: 'warning',
      confirmText: '退出',
      cancelText: '留下',
    })
    userStore.logout()
    toast.success('已安全退出')
    router.push('/login')
  } catch {
    // 取消
  }
}
</script>

<style lang="scss" scoped>
.layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  width: 220px;
  background: $bg-sidebar;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  position: relative;

  &::after {
    content: '';
    position: absolute;
    right: 0;
    top: 0;
    bottom: 0;
    width: 1px;
    background: linear-gradient(to bottom, transparent, rgba(212, 165, 116, 0.08), transparent);
  }
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: $space-lg $space-md;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.brand-icon-sm {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, $color-primary, $color-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(139, 69, 19, 0.3);
  position: relative;
  overflow: hidden;

  &::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.15), transparent);
    border-radius: inherit;
  }
}

.brand-char {
  font-family: $font-serif;
  font-size: 17px;
  color: white;
  font-weight: 600;
  position: relative;
  z-index: 1;
}

.brand-name {
  font-family: $font-serif;
  font-size: 15px;
  color: $text-light;
  letter-spacing: 2px;
  font-weight: 500;
}

.sidebar-nav {
  flex: 1;
  padding: $space-md $space-sm;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border-radius: 10px;
  color: rgba(245, 240, 232, 0.5);
  text-decoration: none;
  font-family: $font-sans;
  font-size: 13.5px;
  transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1);
  position: relative;
  animation: navSlideIn 0.4s ease both;

  &:hover {
    background: rgba(255, 255, 255, 0.05);
    color: rgba(245, 240, 232, 0.85);
    transform: translateX(2px);
  }

  &.active {
    background: rgba(139, 69, 19, 0.35);
    color: $color-accent;
    font-weight: 500;

    .nav-active-dot {
      opacity: 1;
      transform: scale(1);
    }
  }
}

@keyframes navSlideIn {
  from { opacity: 0; transform: translateX(-8px); }
  to { opacity: 1; transform: translateX(0); }
}

.nav-active-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: $color-accent;
  margin-left: auto;
  opacity: 0;
  transform: scale(0);
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

.sidebar-footer {
  padding: 14px $space-md;
  border-top: 1px solid rgba(255, 255, 255, 0.04);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.user-info {
  display: flex;
  align-items: center;
  gap: $space-sm;
}

.user-avatar {
  width: 30px;
  height: 30px;
  border-radius: $radius-full;
  background: linear-gradient(135deg, $color-primary, $color-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  color: white;
  font-weight: 500;
  box-shadow: 0 2px 6px rgba(139, 69, 19, 0.25);
}

.user-name {
  font-family: $font-sans;
  font-size: 12.5px;
  color: rgba(245, 240, 232, 0.65);
}

.logout-btn {
  width: 30px;
  height: 30px;
  border-radius: $radius-sm;
  border: none;
  background: transparent;
  color: rgba(245, 240, 232, 0.3);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all $transition-normal;

  &:hover {
    background: rgba(255, 255, 255, 0.06);
    color: rgba(245, 240, 232, 0.8);
  }
}

.main-content {
  flex: 1;
  overflow: hidden;
  background: var(--app-bg-color, $bg-primary);
  color: var(--app-text-color, $text-primary);
  font-family: var(--app-font-family, $font-serif);
  font-size: var(--app-font-size, 16px);
}
</style>
