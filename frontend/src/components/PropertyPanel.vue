<script setup>
import { ref } from 'vue'
import ImageLightbox from './ImageLightbox.vue'

const props = defineProps({
  project: {
    type: Object,
    required: true,
  },
  exporting: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['export-html', 'export-geogebra', 'update-control'])
const previewOpen = ref(false)
const copied = ref(false)
const exportOpen = ref(false)

async function copyCode() {
  if (!props.project.generation?.geogebra_code) {
    return
  }

  await navigator.clipboard.writeText(props.project.generation.geogebra_code)
  copied.value = true
  window.setTimeout(() => {
    copied.value = false
  }, 1500)
}

function toggleExport() {
  if (!props.project.generation || props.exporting) {
    return
  }
  exportOpen.value = !exportOpen.value
}

function onExport(type) {
  if (!props.project.generation || props.exporting) {
    return
  }
  exportOpen.value = false
  if (type === 'html') {
    emit('export-html')
    return
  }
  emit('export-geogebra')
}
</script>

<template>
  <aside class="property-panel">
    <div style="display: flex; justify-content: space-between; align-items: center;">
      <strong>属性面板</strong>
      <small class="muted"></small>
    </div>

    <section class="panel-section">
      <small class="muted">题图题面</small>
      <button v-if="project.imageDataUrl" class="thumb-card thumb-trigger" type="button" @click="previewOpen = true">
        <img :src="project.imageDataUrl" alt="题图缩略图" />
        <span class="thumb-overlay">点击放大</span>
      </button>
      <div v-else class="thumb-card" style="padding: 18px; color: var(--muted);">尚未上传图片</div>
    </section>

    <section class="panel-section">
      <div class="panel-header-row">
        <small class="muted">GGB指令</small>
        <button class="panel-copy-button" type="button" :disabled="!project.generation?.geogebra_code" @click="copyCode">
          {{ copied ? '已复制' : '复制' }}
        </button>
      </div>
      <div class="code-card">
        <pre>{{ project.generation?.geogebra_code || '尚未生成代码' }}</pre>
      </div>
    </section>

    <section class="panel-section">
      <small class="muted">快捷操作</small>
      <div class="export-stack">
        <button class="button button-primary export-main-button" :disabled="exporting || !project.generation" type="button" @click="toggleExport">
          {{ exporting ? '处理中...' : '导出项目' }}
        </button>
        <div v-if="exportOpen" class="export-card export-options">
          <button class="export-option-row" type="button" :disabled="exporting || !project.generation" @click="onExport('html')">
            <span class="export-badge export-badge-html">HTML</span>
            <span class="export-option-label">交互网页</span>
          </button>
          <button class="export-option-row" type="button" :disabled="exporting || !project.generation" @click="onExport('ggb')">
            <span class="export-badge export-badge-ggb">GGB</span>
            <span class="export-option-label">GeoGebra 文件</span>
          </button>
        </div>
      </div>
    </section>
  </aside>

  <ImageLightbox :open="previewOpen" :image-url="project.imageDataUrl" alt="题图大图预览" @close="previewOpen = false" />
</template>
