<script setup>
import { computed, nextTick, onMounted, watch } from 'vue'

const props = defineProps({
  generation: {
    type: Object,
    default: null,
  },
  controls: {
    type: Array,
    default: () => [],
  },
  filePerspective: {
    type: String,
    default: '',
  },
  fileViewport: {
    type: Object,
    default: null,
  },
  fileUrl: {
    type: String,
    default: '',
  },
})
const emit = defineEmits(['update-control'])

let applet = null
let ggbApi = null
const APPLET_WIDTH = 760
const APPLET_HEIGHT = 540
const elementId = computed(() => `ggb-element-${props.fileUrl ? 'showcase' : 'workspace'}`)
const workspaceAppName = computed(() => (props.generation?.category === '立体几何' ? '3d' : 'geometry'))
const blockedLayoutCommandPatterns = [
  /^SetActiveView\s*\(/i,
  /^ShowAxes\s*\(/i,
  /^ShowGrid\s*\(/i,
]

function sanitizeGeometryLine(line) {
  if (!line) {
    return ''
  }

  const trimmed = line.trim()
  if (!trimmed) {
    return ''
  }

  const isBlockedLayoutCommand = blockedLayoutCommandPatterns.some((pattern) => pattern.test(trimmed))
  return isBlockedLayoutCommand ? '' : trimmed
}

function buildCommandScript() {
  if (!props.generation) {
    return { controlLines: [], geometryLines: [] }
  }

  const controlLines = (props.generation.controls || []).map((control) => `${control.key}=${Number(control.value)}`)
  const geometryLines = (props.generation.geogebra_code || '')
    .split('\n')
    .map((line) => sanitizeGeometryLine(line))
    .filter(Boolean)
  return { controlLines, geometryLines }
}

const activeControls = computed(() => props.generation?.controls || props.controls || [])

function normalizeViewport(viewport) {
  if (!viewport) {
    return null
  }

  const width = viewport.xmax - viewport.xmin
  const height = viewport.ymax - viewport.ymin
  if (width <= 0 || height <= 0) {
    return viewport
  }

  let targetRatio = APPLET_WIDTH / APPLET_HEIGHT
  try {
    const viewProperties = ggbApi?.getViewProperties?.(1)
    const parsed = typeof viewProperties === 'string' ? JSON.parse(viewProperties) : viewProperties
    if (parsed?.width > 0 && parsed?.height > 0) {
      targetRatio = parsed.width / parsed.height
    }
  } catch (error) {
    console.warn('GeoGebra view property read failed:', error)
  }

  const currentRatio = width / height

  if (Math.abs(currentRatio - targetRatio) < 0.0001) {
    return viewport
  }

  if (currentRatio > targetRatio) {
    const targetHeight = width / targetRatio
    const centerY = (viewport.ymin + viewport.ymax) / 2
    return {
      ...viewport,
      ymin: centerY - targetHeight / 2,
      ymax: centerY + targetHeight / 2,
    }
  }

  const targetWidth = height * targetRatio
  const centerX = (viewport.xmin + viewport.xmax) / 2
  return {
    ...viewport,
    xmin: centerX - targetWidth / 2,
    xmax: centerX + targetWidth / 2,
  }
}

function applyViewport(viewport) {
  const normalized = normalizeViewport(viewport)
  if (!normalized) {
    return
  }

  ggbApi.setCoordSystem?.(
    normalized.xmin,
    normalized.xmax,
    normalized.ymin,
    normalized.ymax,
  )
}

function syncControls() {
  if (!ggbApi || !activeControls.value.length) {
    return
  }

  activeControls.value.forEach((control) => {
    try {
      ggbApi.setValue(control.key, Number(control.value))
    } catch (error) {
      console.warn('GeoGebra control sync failed:', control.key, error)
    }
  })
}

function normalizePointLabels() {
  if (!ggbApi) {
    return
  }

  try {
    const objectNames = ggbApi.getAllObjectNames?.() || []
    objectNames.forEach((name) => {
      const type = ggbApi.getObjectType?.(name)
      if (type === 'point' || type === 'point3d') {
        ggbApi.setLabelStyle?.(name, 0)
      }
    })
  } catch (error) {
    console.warn('GeoGebra point label normalization failed:', error)
  }
}

function injectCommands() {
  if (!ggbApi || !props.generation?.geogebra_code?.trim()) {
    return
  }

  const isSolidGeometry = props.generation?.category === '立体几何'

  try {
    ggbApi.setErrorDialogsActive(false)
    ggbApi.setRepaintingActive(false)
    ggbApi.newConstruction()
    if (isSolidGeometry) {
      // `appName: 3d` already boots the 3D view. Forcing `G` switches back to
      // the 2D graphics plane and makes 3D constructions appear blank.
      ggbApi.showAllObjects?.()
    } else {
      ggbApi.setGridVisible(true)
      ggbApi.setAxesVisible(true, true)
      applyViewport({ xmin: -8, xmax: 8, ymin: -5, ymax: 5 })
    }
  } catch (error) {
    console.warn('GeoGebra setup failed:', error)
  }

  const { controlLines, geometryLines } = buildCommandScript()

  controlLines.forEach((command) => {
    const ok = ggbApi.evalCommand(command)
    if (!ok) {
      console.warn('GeoGebra control command failed:', command)
    }
  })

  geometryLines.forEach((command) => {
    const ok = ggbApi.evalCommand(command)
    if (!ok) {
      console.warn('GeoGebra geometry command failed:', command)
    }
  })

  syncControls()
  normalizePointLabels()
  ggbApi.setRepaintingActive(true)
  ggbApi.refreshViews()
  if (isSolidGeometry) {
    ggbApi.showAllObjects?.()
  } else {
    applyViewport({ xmin: -8, xmax: 8, ymin: -5, ymax: 5 })
  }
}

function applyFileLayout() {
  if (!ggbApi || !props.fileUrl) {
    return
  }

  const targetPerspective = props.filePerspective || 'G'

  const apply = () => {
    try {
      ggbApi.setPerspective?.(targetPerspective)
      ggbApi.setAlgebraViewVisible?.(false)
      if (props.fileViewport && targetPerspective === 'G') {
        applyViewport(props.fileViewport)
      }
    } catch (error) {
      console.warn('GeoGebra file layout setup failed:', error)
    }
  }

  apply()
  window.setTimeout(apply, 80)
  window.setTimeout(apply, 240)
}

function destroyApplet() {
  if (ggbApi?.remove) {
    try {
      ggbApi.remove()
    } catch (error) {
      console.warn('GeoGebra cleanup failed:', error)
    }
  }

  const mountNode = document.getElementById(elementId.value)
  if (mountNode) {
    mountNode.innerHTML = ''
  }

  applet = null
  ggbApi = null
}

function buildAppletConfig() {
  const baseConfig = {
    appName: props.fileUrl ? 'classic' : workspaceAppName.value,
    width: APPLET_WIDTH,
    height: APPLET_HEIGHT,
    showToolBar: false,
    showAlgebraInput: false,
    showAlgebraView: false,
    showMenuBar: false,
    showResetIcon: false,
    showZoomButtons: false,
    showAnimationButton: false,
    showSuggestionButtons: false,
    allowStyleBar: false,
    enable3d: props.fileUrl ? undefined : props.generation?.category === '立体几何',
    enableShiftDragZoom: true,
    enableRightClick: false,
    id: elementId.value,
    appletOnLoad(api) {
      ggbApi = api
      try {
        api.setAlgebraViewVisible?.(false)
      } catch (error) {
        console.warn('GeoGebra algebra view hide failed:', error)
      }
      if (props.fileUrl) {
        applyFileLayout()
        return
      }
      injectCommands()
    },
  }

  if (props.fileUrl) {
    return {
      ...baseConfig,
      filename: props.fileUrl,
    }
  }

  return baseConfig
}

function initApplet() {
  if (!window.GGBApplet) {
    return
  }

  destroyApplet()
  applet = new window.GGBApplet(buildAppletConfig(), true)
  applet.inject(elementId.value)
}

function ensureScript() {
  if (window.GGBApplet) {
    initApplet()
    return
  }

  const existing = document.querySelector('script[data-geogebra]')
  if (existing) {
    existing.addEventListener('load', initApplet, { once: true })
    return
  }

  const script = document.createElement('script')
  script.src = 'https://www.geogebra.org/apps/deployggb.js'
  script.dataset.geogebra = 'true'
  script.addEventListener('load', initApplet, { once: true })
  document.head.appendChild(script)
}

onMounted(() => {
  ensureScript()
})

watch(() => props.generation?.geogebra_code, injectCommands)
watch(() => props.generation?.controls, syncControls, { deep: true })
watch(() => props.controls, syncControls, { deep: true })
watch(
  () => props.generation,
  async (nextGeneration, previousGeneration) => {
    if (props.fileUrl) {
      return
    }
    if (nextGeneration || !previousGeneration) {
      return
    }
    await nextTick()
    ensureScript()
  },
)
watch(
  () => props.generation?.category,
  async (nextCategory, previousCategory) => {
    if (props.fileUrl || nextCategory === previousCategory) {
      return
    }
    await nextTick()
    ensureScript()
  },
)
watch(
  () => props.fileUrl,
  async (nextUrl, previousUrl) => {
    if (!nextUrl || nextUrl === previousUrl) {
      return
    }
    await nextTick()
    ensureScript()
  },
)

function getGgbBase64() {
  if (!ggbApi) {
    return Promise.reject(new Error('GeoGebra 画布尚未初始化完成'))
  }

  return new Promise((resolve) => {
    ggbApi.getBase64((value) => resolve(value))
  })
}

defineExpose({
  getGgbBase64,
})
</script>

<template>
  <section class="workspace-card canvas-card">
    <div class="canvas-shell">
      <div :id="elementId" style="width: 100%; min-height: 510px;" />
      <div v-if="activeControls.length" class="canvas-control-overlay">
        <div v-for="control in activeControls" :key="control.key" class="canvas-control-chip">
          <div class="canvas-control-head">
            <strong>{{ control.label }}</strong>
            <small>{{ control.value }}</small>
          </div>
          <input
            class="canvas-control-slider"
            type="range"
            :min="control.min"
            :max="control.max"
            :step="control.step"
            :value="control.value"
            @input="emit('update-control', { key: control.key, value: Number($event.target.value) })"
          />
          <span>{{ control.min }} - {{ control.max }}</span>
        </div>
      </div>
      <div v-if="!fileUrl && !generation?.geogebra_code" class="canvas-placeholder">
        画板准备就绪，生成后会在这里显示 GeoGebra 可视化
      </div>
    </div>
  </section>
</template>
