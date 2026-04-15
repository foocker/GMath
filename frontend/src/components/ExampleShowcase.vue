<script setup>
import { computed, ref, watch } from 'vue'
import GeoGebraCanvas from './GeoGebraCanvas.vue'
import ImageLightbox from './ImageLightbox.vue'
import { exampleCases, resolveExampleCase } from '../data/exampleShowcase'

const activeCaseId = ref(exampleCases[0]?.id ?? '')
const previewOpen = ref(false)

const activeCase = computed(() => resolveExampleCase(activeCaseId.value))
const activeControls = ref([])

function cloneControls(controls = []) {
  return controls.map((control) => ({ ...control }))
}

function selectCase(caseId) {
  activeCaseId.value = caseId
}

function updateControl({ key, value }) {
  const control = activeControls.value.find((item) => item.key === key)
  if (!control) {
    return
  }
  control.value = value
}

watch(
  activeCase,
  (nextCase) => {
    activeControls.value = cloneControls(nextCase?.controls || [])
  },
  { immediate: true },
)
</script>

<template>
  <div class="example-showcase">
    <div class="example-list" role="tablist" aria-label="案例列表">
      <button
        v-for="item in exampleCases"
        :key="item.id"
        class="example-item example-card-button"
        :class="{ active: item.id === activeCase.id }"
        type="button"
        role="tab"
        :aria-selected="item.id === activeCase.id"
        @click="selectCase(item.id)"
      >
        <h4>{{ item.title }}</h4>
        <p>{{ item.description }}</p>
      </button>
    </div>

    <div class="example-stage">
      <div class="example-screen example-stage-frame">
        <GeoGebraCanvas
          :file-url="activeCase.fileUrl"
          :controls="activeControls"
          :file-perspective="activeCase.perspective"
          :file-viewport="activeCase.viewport"
          @update-control="updateControl"
        />

        <button class="example-source-thumb" type="button" @click="previewOpen = true">
          <span class="example-source-badge">原始题图</span>
          <img :src="activeCase.imageUrl" :alt="`${activeCase.title} 原图缩略图`" />
          <span class="thumb-overlay">点击放大</span>
        </button>
      </div>
    </div>

    <ImageLightbox
      :open="previewOpen"
      :image-url="activeCase.imageUrl"
      :alt="`${activeCase.title} 原图大图预览`"
      @close="previewOpen = false"
    />
  </div>
</template>
