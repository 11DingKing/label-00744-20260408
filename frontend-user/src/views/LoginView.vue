<template>
  <div class="login-page">
    <div class="login-bg">
      <div class="bg-circle bg-circle--1"></div>
      <div class="bg-circle bg-circle--2"></div>
      <div class="bg-circle bg-circle--3"></div>
      <div class="bg-pattern"></div>
      <!-- 装饰性汉字 -->
      <div class="bg-deco-chars">
        <span class="deco-char" style="top:12%;left:8%;animation-delay:0s">禅</span>
        <span class="deco-char" style="top:68%;right:12%;animation-delay:2s">悟</span>
        <span class="deco-char" style="bottom:15%;left:18%;animation-delay:4s">空</span>
        <span class="deco-char" style="top:25%;right:22%;animation-delay:1s">慧</span>
      </div>
    </div>

    <div class="login-card" :class="{ 'card-shake': shaking }">
      <div class="login-brand">
        <div class="brand-icon">
          <div class="icon-ring icon-ring--outer"></div>
          <div class="icon-ring icon-ring--inner"></div>
          <span class="icon-text">般</span>
        </div>
        <h1 class="brand-title">般若文生</h1>
        <p class="brand-subtitle">以智慧之光，照见文字般若</p>
      </div>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        class="login-form"
        @submit.prevent="handleSubmit"
      >
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            :placeholder="isRegister ? '设置用户名' : '用户名'"
            :prefix-icon="User"
            size="large"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            :placeholder="isRegister ? '设置密码（至少6位）' : '密码'"
            :prefix-icon="Lock"
            size="large"
            show-password
            @keyup.enter="handleSubmit"
          />
        </el-form-item>

        <Transition name="field-slide">
          <el-form-item v-if="isRegister" prop="nickname">
            <el-input
              v-model="form.nickname"
              placeholder="昵称（选填）"
              :prefix-icon="UserFilled"
              size="large"
            />
          </el-form-item>
        </Transition>

        <el-button
          type="primary"
          size="large"
          class="login-btn"
          :loading="loading"
          @click="handleSubmit"
        >
          <Transition name="btn-text" mode="out-in">
            <span :key="isRegister ? 'reg' : 'login'">
              {{ isRegister ? '注 册' : '登 录' }}
            </span>
          </Transition>
        </el-button>

        <div class="login-switch">
          <span @click="toggleMode">
            {{ isRegister ? '已有账号？去登录' : '没有账号？去注册' }}
          </span>
        </div>
      </el-form>

      <div class="login-footer">
        <div class="footer-line"></div>
        <p>一花一世界 · 一叶一菩提</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, UserFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import toast from '@/utils/toast'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const isRegister = ref(false)
const shaking = ref(false)

const form = reactive({ username: '', password: '', nickname: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
}

function toggleMode() {
  isRegister.value = !isRegister.value
  formRef.value?.clearValidate()
}

function triggerShake() {
  shaking.value = true
  setTimeout(() => { shaking.value = false }, 500)
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) { triggerShake(); return }

  loading.value = true
  try {
    if (isRegister.value) {
      await userStore.register(form.username, form.password, form.nickname)
      toast.success('注册成功，欢迎加入')
    } else {
      await userStore.login(form.username, form.password)
      toast.success('登录成功')
    }
    router.push('/')
  } catch (e) {
    triggerShake()
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(145deg, #F5F0E8 0%, #EDE5D8 40%, #E0D5C4 100%);
  position: relative;
  overflow: hidden;
}

.login-bg {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.bg-circle {
  position: absolute;
  border-radius: 50%;

  &--1 {
    width: 650px;
    height: 650px;
    background: radial-gradient(circle, rgba(139, 69, 19, 0.06), transparent 70%);
    top: -220px;
    right: -120px;
    animation: floatSlow 22s ease-in-out infinite;
  }

  &--2 {
    width: 450px;
    height: 450px;
    background: radial-gradient(circle, rgba(212, 165, 116, 0.07), transparent 70%);
    bottom: -120px;
    left: -80px;
    animation: floatSlow 18s ease-in-out infinite reverse;
  }

  &--3 {
    width: 320px;
    height: 320px;
    background: radial-gradient(circle, rgba(200, 169, 110, 0.05), transparent 70%);
    top: 45%;
    left: 45%;
    animation: pulseSoft 12s ease-in-out infinite;
  }
}

.bg-pattern {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(circle at 1px 1px, rgba(139, 69, 19, 0.025) 1px, transparent 0);
  background-size: 36px 36px;
}

.bg-deco-chars {
  position: absolute;
  inset: 0;
}

.deco-char {
  position: absolute;
  font-family: $font-serif;
  font-size: 72px;
  font-weight: 300;
  color: rgba(139, 69, 19, 0.03);
  animation: charFloat 16s ease-in-out infinite;
  user-select: none;
}

@keyframes floatSlow {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-25px) rotate(3deg); }
}

@keyframes pulseSoft {
  0%, 100% { opacity: 0.5; transform: scale(1); }
  50% { opacity: 0.8; transform: scale(1.08); }
}

@keyframes charFloat {
  0%, 100% { transform: translateY(0); opacity: 0.03; }
  50% { transform: translateY(-12px); opacity: 0.06; }
}

// ===== Card =====
.login-card {
  width: 420px;
  background: rgba(253, 251, 247, 0.88);
  backdrop-filter: blur(28px) saturate(1.4);
  border-radius: 20px;
  padding: 44px 36px 36px;
  box-shadow:
    0 12px 48px rgba(44, 24, 16, 0.1),
    0 2px 8px rgba(44, 24, 16, 0.04),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  position: relative;
  z-index: 1;
  animation: cardEnter 0.7s cubic-bezier(0.22, 1, 0.36, 1);

  &.card-shake {
    animation: shake 0.45s ease;
  }
}

@keyframes cardEnter {
  from { opacity: 0; transform: translateY(24px) scale(0.97); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  15% { transform: translateX(-6px); }
  30% { transform: translateX(5px); }
  45% { transform: translateX(-4px); }
  60% { transform: translateX(3px); }
  75% { transform: translateX(-2px); }
}

// ===== Brand =====
.login-brand {
  text-align: center;
  margin-bottom: 32px;
}

.brand-icon {
  width: 68px;
  height: 68px;
  margin: 0 auto 16px;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid;

  &--outer {
    inset: 0;
    border-color: rgba(139, 69, 19, 0.12);
    animation: ringRotate 20s linear infinite;
  }

  &--inner {
    inset: 8px;
    border-color: rgba(212, 165, 116, 0.2);
    animation: ringRotate 14s linear infinite reverse;
  }
}

@keyframes ringRotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.icon-text {
  font-family: $font-serif;
  font-size: 26px;
  font-weight: 600;
  color: $color-primary;
  position: relative;
  z-index: 1;
}

.brand-title {
  font-family: $font-serif;
  font-size: 28px;
  font-weight: 600;
  color: $color-primary;
  letter-spacing: 5px;
  margin-bottom: 8px;
}

.brand-subtitle {
  font-family: $font-sans;
  font-size: 12.5px;
  color: $text-muted;
  letter-spacing: 2px;
}

// ===== Form =====
.login-form {
  :deep(.el-form-item) {
    margin-bottom: 18px;
  }

  :deep(.el-input__wrapper) {
    border-radius: 10px;
    box-shadow: 0 0 0 1px rgba(232, 223, 208, 0.8);
    background: rgba(255, 255, 255, 0.55);
    padding: 2px 12px;
    transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);

    &:hover {
      box-shadow: 0 0 0 1px rgba(139, 69, 19, 0.25);
      background: rgba(255, 255, 255, 0.7);
    }

    &.is-focus {
      box-shadow: 0 0 0 1.5px $color-primary, 0 0 0 4px rgba(139, 69, 19, 0.08);
      background: rgba(255, 255, 255, 0.8);
    }
  }

  :deep(.el-input__prefix .el-icon) {
    color: $text-muted;
    transition: color $transition-normal;
  }

  :deep(.is-focus .el-input__prefix .el-icon) {
    color: $color-primary;
  }
}

.login-btn {
  width: 100%;
  height: 46px;
  font-size: 15px;
  letter-spacing: 5px;
  border-radius: 12px;
  background: linear-gradient(135deg, $color-primary, $color-primary-light);
  border: none;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  position: relative;
  overflow: hidden;

  &::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.1), transparent);
    opacity: 0;
    transition: opacity 0.3s;
  }

  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(139, 69, 19, 0.28);

    &::after { opacity: 1; }
  }

  &:active {
    transform: translateY(0);
  }
}

.login-switch {
  text-align: center;
  margin-top: 16px;

  span {
    font-family: $font-sans;
    font-size: 13px;
    color: $color-primary;
    cursor: pointer;
    transition: all $transition-fast;
    position: relative;

    &::after {
      content: '';
      position: absolute;
      bottom: -2px;
      left: 50%;
      width: 0;
      height: 1px;
      background: $color-primary;
      transition: all 0.25s ease;
      transform: translateX(-50%);
    }

    &:hover::after {
      width: 100%;
    }
  }
}

.login-footer {
  text-align: center;
  margin-top: 28px;
}

.footer-line {
  width: 60px;
  height: 1px;
  background: linear-gradient(90deg, transparent, $border-light, transparent);
  margin: 0 auto 14px;
}

.login-footer p {
  font-family: $font-serif;
  font-size: 11.5px;
  color: rgba($text-muted, 0.7);
  letter-spacing: 3px;
}

// ===== Transitions =====
.field-slide-enter-active {
  animation: fieldIn 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.field-slide-leave-active {
  animation: fieldOut 0.25s ease;
}

@keyframes fieldIn {
  from { opacity: 0; max-height: 0; transform: translateY(-8px); }
  to { opacity: 1; max-height: 80px; transform: translateY(0); }
}

@keyframes fieldOut {
  from { opacity: 1; max-height: 80px; }
  to { opacity: 0; max-height: 0; transform: translateY(-8px); }
}

.btn-text-enter-active,
.btn-text-leave-active {
  transition: all 0.2s ease;
}
.btn-text-enter-from { opacity: 0; transform: translateY(6px); }
.btn-text-leave-to { opacity: 0; transform: translateY(-6px); }
</style>
