<script setup>
import { onMounted, reactive } from 'vue'
import { api } from '../api'
import { persistStore, store } from '../store'

const form = reactive({
  base_url: '',
  api_key: '',
  model: 'gemini-2.5-pro',
})

const ui = reactive({
  loading: false,
  saving: false,
  message: '',
  error: '',
})

async function loadSettings() {
  ui.loading = true
  try {
    const settings = await api.getSettings()
    Object.assign(form, settings)
    store.settings = settings
    persistStore()
  } catch (error) {
    ui.error = error.message
  } finally {
    ui.loading = false
  }
}

async function saveSettings() {
  ui.saving = true
  ui.error = ''
  ui.message = ''
  try {
    const saved = await api.saveSettings(form)
    Object.assign(form, saved)
    store.settings = saved
    persistStore()
    ui.message = '设置已保存'
  } catch (error) {
    ui.error = error.message
  } finally {
    ui.saving = false
  }
}

onMounted(loadSettings)
</script>

<template>
  <div class="settings-page">
    <aside class="sidebar">
      <router-link to="/" class="brand">
        <span class="brand-badge">GG</span>
        <span>MathMover</span>
      </router-link>

      <router-link class="button button-secondary sidebar-action" to="/dashboard">返回编辑器</router-link>

      <div class="profile-menu">
        <div class="profile-link" style="border-color: rgba(15, 181, 103, 0.55);">
          <strong>API 配置</strong>
          <small>Base URL / API Key / Model</small>
        </div>
      </div>
    </aside>

    <main class="settings-main">
      <h1 style="margin-top: 0;">API 设置</h1>
      <p class="section-subtitle" style="max-width: 720px; margin: 0 0 24px;">
        
      </p>

      <section class="settings-panel">
        <div v-if="ui.error" class="status-banner" style="background: rgba(227, 79, 79, 0.1); color: #be3131; margin-bottom: 16px;">
          {{ ui.error }}
        </div>
        <div v-if="ui.message" class="status-banner" style="margin-bottom: 16px;">
          {{ ui.message }}
        </div>

        <form class="settings-form" @submit.prevent="saveSettings">
          <label>
            Base URL
            <input v-model="form.base_url" placeholder="例如：https://your-proxy.example.com/v1" />
            <small class="field-hint">后端会自动补全到 `/chat/completions`。</small>
          </label>

          <label>
            API Key
            <input v-model="form.api_key" type="password" placeholder="sk-..." />
          </label>

          <label>
            Model
            <input v-model="form.model" placeholder="gemini-2.5-pro" />
          </label>

          <button class="button button-primary" :disabled="ui.loading || ui.saving">
            {{ ui.saving ? '保存中...' : '保存设置' }}
          </button>
        </form>
      </section>
    </main>
  </div>
</template>
