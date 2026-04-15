import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './styles.css'
import { clearProjects } from './lib/projectRepository'

const CACHE_PURGE_KEY = 'mathmover-project-cache-purged-v2'

if (!localStorage.getItem(CACHE_PURGE_KEY)) {
  clearProjects()
    .catch((error) => {
      console.warn('清理旧项目缓存失败:', error)
    })
    .finally(() => {
      localStorage.setItem(CACHE_PURGE_KEY, '1')
    })
}

createApp(App).use(router).mount('#app')
