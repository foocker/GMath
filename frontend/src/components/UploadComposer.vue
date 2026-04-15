<script setup>
import { computed } from 'vue'

const props = defineProps({
  project: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['select-image', 'generate', 'update:prompt'])
const actionLabel = computed(() => {
  if (props.loading) {
    return '生成中...'
  }
  return props.project.generation ? '重新生成' : '生成演示'
})

function onFileChange(event) {
  const [file] = event.target.files || []
  if (file) {
    emit('select-image', file)
  }
}
</script>

<template>
  <section class="workspace-card">
    <div class="composer">
      <label class="upload-box">
        <template v-if="project.imageDataUrl">
          <img :src="project.imageDataUrl" :alt="project.imageName || '题图预览'" />
          <span class="upload-overlay">
            <strong>更换图片</strong>
            <small>点击重新上传新的题图</small>
          </span>
        </template>
        <template v-else>
          <div>
            <div style="font-size: 24px;">☁</div>
            <div>点击上传题目图片</div>
          </div>
        </template>
        <input hidden type="file" accept="image/*" @change="onFileChange" />
      </label>

      <div>
        <div style="font-weight: 700; margin-bottom: 10px;">
          {{ project.imageDataUrl ? '图片已就绪' : '上传题目图片' }}
        </div>
        <textarea
          :value="project.prompt"
          @input="$emit('update:prompt', $event.target.value)"
          placeholder="在此输入题目内容或补充信息，例如：请突出角度变化、轨迹、焦点性质"
        />
      </div>

      <button class="button button-secondary" :disabled="loading" @click="$emit('generate')">
        {{ actionLabel }}
      </button>
    </div>
  </section>
</template>
