<template>
  <header class="top-nav">
    <router-link to="/" class="brand">
      <span class="brand-badge">G</span>
      <span>MathMover</span>
    </router-link>

    <nav class="nav-links">
      <a href="#features">功能特性</a>
      <a href="#examples">案例展示</a>
    </nav>

    <div class="nav-actions">
      <router-link to="/profile" class="button button-secondary">API 设置</router-link>
      <router-link to="/dashboard" class="button button-primary">开始创作</router-link>
    </div>
  </header>
</template>
