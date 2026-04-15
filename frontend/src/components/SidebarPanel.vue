<script setup>
defineProps({
  recentProjects: {
    type: Array,
    default: () => [],
  },
  onNewProject: {
    type: Function,
    required: true,
  },
  onSelectProject: {
    type: Function,
    required: true,
  },
  activeProjectName: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <aside class="sidebar">
    <router-link to="/" class="brand">
      <span class="brand-badge">G</span>
      <span>MathMover</span>
    </router-link>

    <button class="button button-primary sidebar-action" @click="onNewProject">+ 新建课件</button>

    <div class="recent-list">
      <small class="muted">最近历史</small>
      <div v-if="recentProjects.length === 0" class="recent-item">
        <strong>暂无项目</strong>
        <small>生成后会显示在这里</small>
      </div>
      <button
        v-for="item in recentProjects"
        :key="item.id || `${item.name}-${item.timestamp}`"
        class="recent-item recent-item-button"
        :class="{ 'recent-item-active': item.name === activeProjectName }"
        type="button"
        @click="onSelectProject(item)"
      >
        <div class="recent-item-row">
          <img
            v-if="item.sourceImageDataUrl || item.snapshot?.imageDataUrl"
            :src="item.sourceImageDataUrl || item.snapshot?.imageDataUrl"
            alt="历史题图缩略图"
            class="recent-item-thumb"
          />
          <div class="recent-item-copy">
            <strong>{{ item.name }}</strong>
            <small>{{ item.category || item.subject }} · {{ item.timestamp }}</small>
          </div>
        </div>
      </button>
    </div>

  </aside>
</template>
