<script setup>
const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
  imageUrl: {
    type: String,
    default: '',
  },
  alt: {
    type: String,
    default: '图片预览',
  },
})

const emit = defineEmits(['close'])
</script>

<template>
  <div v-if="open && imageUrl" class="image-lightbox" @click.self="emit('close')">
    <button class="lightbox-close" type="button" @click="emit('close')">关闭</button>
    <img :src="imageUrl" :alt="alt" class="lightbox-image" />
  </div>
</template>
