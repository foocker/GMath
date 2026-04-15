<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import GeoGebraCanvas from '../components/GeoGebraCanvas.vue'
import PropertyPanel from '../components/PropertyPanel.vue'
import SidebarPanel from '../components/SidebarPanel.vue'
import UploadComposer from '../components/UploadComposer.vue'
import { createEmptyProject, loadProjectFromHistory, persistStore, rememberProject, store } from '../store'
import { buildGgbFilename, buildProjectName, buildProjectRecord, formatProjectTimestamp, normalizeCategory } from '../lib/projectMetadata'
import { listProjects, saveProjectRecord } from '../lib/projectRepository'

const ui = reactive({
  loading: false,
  exporting: false,
  error: '',
  success: '',
})

const currentProject = computed(() => store.project)
const canvasRef = ref(null)

function resetProject() {
  store.project = createEmptyProject()
  ui.error = ''
  ui.success = ''
  persistStore()
}

function selectHistoryProject(entry) {
  loadProjectFromHistory(entry)
  ui.error = ''
  ui.success = `已载入项目：${entry.name}`
}

async function refreshRecentProjects() {
  try {
    const records = await listProjects()
    if (records.length) {
      store.recentProjects = records.map((record) => ({
        id: record.id,
        name: record.name,
        subject: record.category,
        category: record.category,
        timestamp: record.updatedAt,
        sourceImageDataUrl: record.sourceImageDataUrl,
        sourceImageName: record.sourceImageName,
        prompt: record.prompt || '',
        generation: record.generation,
      }))
      persistStore()
    }
  } catch (error) {
    console.warn('加载本地项目历史失败:', error)
  }
}

function updatePrompt(value) {
  store.project.prompt = value
  persistStore()
}

function updateControl({ key, value }) {
  if (!store.project.generation?.controls) {
    return
  }

  const control = store.project.generation.controls.find((item) => item.key === key)
  if (!control) {
    return
  }

  control.value = value
  persistStore()
}

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const image = new Image()
    image.onload = () => resolve(image)
    image.onerror = reject
    image.src = src
  })
}

function canvasToDataUrl(canvas, quality = 0.9) {
  return canvas.toDataURL('image/jpeg', quality)
}

async function normalizeImageFile(file) {
  const originalDataUrl = await readFileAsDataUrl(file)
  const image = await loadImage(originalDataUrl)
  const maxWidth = 1800
  const maxHeight = 1800
  const scale = Math.min(1, maxWidth / image.width, maxHeight / image.height)

  if (scale === 1 && file.size <= 800 * 1024) {
    return originalDataUrl
  }

  const canvas = document.createElement('canvas')
  canvas.width = Math.max(1, Math.round(image.width * scale))
  canvas.height = Math.max(1, Math.round(image.height * scale))

  const context = canvas.getContext('2d')
  if (!context) {
    return originalDataUrl
  }

  context.fillStyle = '#ffffff'
  context.fillRect(0, 0, canvas.width, canvas.height)
  context.drawImage(image, 0, 0, canvas.width, canvas.height)

  let normalized = canvasToDataUrl(canvas, 0.92)
  if (normalized.length > 1_600_000) {
    normalized = canvasToDataUrl(canvas, 0.82)
  }
  return normalized
}

async function onSelectImage(file) {
  store.project.imageDataUrl = await normalizeImageFile(file)
  store.project.imageName = file.name
  store.project.generation = null
  if (!store.project.id) {
    store.project.id = globalThis.crypto?.randomUUID?.() || `${Date.now()}`
  }
  if (store.project.name === '未命名课件') {
    store.project.name = file.name.replace(/\.[^.]+$/, '')
  }
  ui.success = '图片已加载'
  ui.error = ''
  persistStore()
}

async function generate() {
  if (!store.project.imageDataUrl) {
    ui.error = '请先上传题目图片。'
    return
  }

  ui.loading = true
  ui.error = ''
  ui.success = ''

  try {
    const generation = await api.generate({
      project_name: store.project.name,
      prompt: '',
      image_data_url: store.project.imageDataUrl,
    })
    const timestamp = formatProjectTimestamp()
    const category = normalizeCategory(generation.category)
    store.project.generation = generation
    store.project.subject = category
    store.project.name = buildProjectName(category, timestamp)
    if (!store.project.id) {
      store.project.id = globalThis.crypto?.randomUUID?.() || `${Date.now()}`
    }

    await saveProjectRecord(
      buildProjectRecord({
        id: store.project.id,
        category,
        timestamp,
        imageDataUrl: store.project.imageDataUrl,
        imageName: store.project.imageName,
        generation,
      }),
    )
    await refreshRecentProjects()
    rememberProject()
    ui.success = '生成完成'
  } catch (error) {
    ui.error = error.message
  } finally {
    ui.loading = false
    persistStore()
  }
}

function downloadPayload(payload) {
  const blob = new Blob([payload.content], { type: payload.mime_type })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = payload.filename
  link.click()
  URL.revokeObjectURL(url)
}

function base64ToBlob(base64, mimeType) {
  const binary = atob(base64)
  const bytes = new Uint8Array(binary.length)
  for (let index = 0; index < binary.length; index += 1) {
    bytes[index] = binary.charCodeAt(index)
  }
  return new Blob([bytes], { type: mimeType })
}

async function exportProject(type) {
  if (!store.project.generation) {
    return
  }

  ui.exporting = true
  ui.error = ''

  const payload = {
    project_name: store.project.name,
    source_image_name: store.project.imageName,
    original_prompt: store.project.prompt,
    generation: store.project.generation,
  }

  try {
    if (type === 'html') {
      const result = await api.exportHtml(payload)
      downloadPayload(result)
    } else {
      const base64 = await canvasRef.value.getGgbBase64()
      const blob = base64ToBlob(base64, 'application/vnd.geogebra.file')
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = buildGgbFilename(store.project.imageName, store.project.name)
      link.click()
      URL.revokeObjectURL(url)
    }
    ui.success = '导出成功'
  } catch (error) {
    ui.error = error.message
  } finally {
    ui.exporting = false
  }
}

onMounted(() => {
  refreshRecentProjects()
})
</script>

<template>
  <div class="workspace-layout">
    <SidebarPanel
      :recent-projects="store.recentProjects"
      :on-new-project="resetProject"
      :on-select-project="selectHistoryProject"
      :active-project-name="currentProject.name"
    />

    <main class="workspace-main">
      <div class="workspace-project-anchor">
        <div class="button button-secondary workspace-project-chip" style="cursor: default;">项目 / {{ currentProject.subject }}</div>
      </div>

      <div class="workspace-stack workspace-stack-centered">

        <div v-if="ui.error" class="status-banner" style="background: rgba(227, 79, 79, 0.1); color: #be3131;">
          {{ ui.error }}
        </div>
        <div v-if="ui.success" class="status-banner">
          {{ ui.success }}
        </div>

        <UploadComposer
          :project="currentProject"
          :loading="ui.loading"
          @select-image="onSelectImage"
          @generate="generate"
          @update:prompt="updatePrompt"
        />

        <GeoGebraCanvas ref="canvasRef" :generation="currentProject.generation" @update-control="updateControl" />
      </div>
    </main>

    <PropertyPanel
      :project="currentProject"
      :exporting="ui.exporting"
      @export-html="exportProject('html')"
      @export-geogebra="exportProject('geogebra')"
      @update-control="updateControl"
    />
  </div>
</template>
