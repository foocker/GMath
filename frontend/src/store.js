import { reactive } from 'vue'
import { createProjectSnapshot, formatProjectTimestamp } from './lib/projectMetadata'

const persisted = JSON.parse(localStorage.getItem('mathmover-open-state') || 'null')
const PROJECT_CACHE_VERSION = 2

function createEmptyProject() {
  return {
    id: '',
    name: '未命名课件',
    subject: '平面几何',
    prompt: '',
    imageDataUrl: '',
    imageName: '',
    generation: null,
  }
}

function cloneProject(project) {
  return JSON.parse(JSON.stringify(project))
}

function normalizePersistedState(value) {
  const baseState = {
    cacheVersion: PROJECT_CACHE_VERSION,
    settings: {
      base_url: '',
      api_key: '',
      model: 'gemini-2.5-pro',
      ...(value?.settings || {}),
    },
    project: createEmptyProject(),
    recentProjects: [],
  }

  if (!value || value.cacheVersion !== PROJECT_CACHE_VERSION) {
    return baseState
  }

  return {
    ...baseState,
    ...value,
    cacheVersion: PROJECT_CACHE_VERSION,
    project: value.project ? cloneProject(value.project) : createEmptyProject(),
    recentProjects: Array.isArray(value.recentProjects) ? value.recentProjects : [],
  }
}

export const store = reactive(
  normalizePersistedState(persisted),
)

export function persistStore() {
  localStorage.setItem('mathmover-open-state', JSON.stringify(store))
}

export function rememberProject() {
  const entry = {
    id: store.project.id,
    name: store.project.name,
    subject: store.project.subject,
    category: store.project.generation?.category || '其他',
    timestamp: formatProjectTimestamp(),
    snapshot: createProjectSnapshot(store.project),
  }
  store.recentProjects = [entry, ...store.recentProjects.filter((item) => item.name !== entry.name)].slice(0, 6)
  persistStore()
}

export function loadProjectFromHistory(entry) {
  if (!entry?.snapshot && !entry?.sourceImageDataUrl) {
    return
  }
  if (entry.snapshot) {
    store.project = cloneProject(entry.snapshot)
  } else {
    store.project = {
      id: entry.id || '',
      name: entry.name,
      subject: entry.subject || entry.category || '其他',
      prompt: entry.prompt || '',
      imageDataUrl: entry.sourceImageDataUrl || '',
      imageName: entry.sourceImageName || '',
      generation: cloneProject(entry.generation || null),
    }
  }
  persistStore()
}

export { createEmptyProject }
