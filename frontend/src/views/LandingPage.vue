<script setup>
import TopNav from '../components/TopNav.vue'
import ExampleShowcase from '../components/ExampleShowcase.vue'
</script>

<template>
  <div class="site-shell">
    <TopNav />

    <main class="landing">
      <section class="hero">
        <div class="eyebrow">播种逻辑思维的种子</div>
        <h1>
          让数学可视化，
          <br />
          <span class="hero-highlight">仅需数秒</span>
        </h1>
        <p>
          一个有生命力的创作空间，让抽象问题绽放为交互式几何。 上传一张快照，让我们的 AI 将其培育为动态的 GeoGebra 画布。
        </p>
        <div style="display: flex; gap: 14px; flex-wrap: wrap; justify-content: center;">
          <router-link class="button button-primary" to="/dashboard">免费试用</router-link>
          <a class="button button-secondary" href="#examples">观看演示</a>
        </div>
        <div class="hero-preview">
          <img src="/resources/ui/首页1.png" alt="MathMover 首页参考图" />
        </div>
      </section>

      <section id="features" class="section">
        <div class="feature-heading">
          <h2 class="section-title feature-title">
            不仅是工具，
            <br />
            更是思维的延伸
          </h2>
          <p class="section-subtitle feature-subtitle">五大核心引擎，重塑数学探索体验</p>
        </div>

        <div class="feature-grid">
          <article class="feature-card feature-interactive">
            <div class="eyebrow">AI 视觉解析</div>
            <h3>从拍照到图逻辑</h3>
            <p>强大的 AI 视觉引擎，不仅能看懂题目，更能读懂隐含的几何约束。无论是手写草稿还是书本截图，瞬间将其转化为可运行的严谨代码。</p>
            <div class="tag-list">
              <span class="tag">OCR 识别</span>
              <span class="tag">语义理解</span>
              <span class="tag">代码生成</span>
            </div>
          </article>

          <article class="info-card feature-interactive">
            <div class="eyebrow">全维度引擎</div>
            <h3>全维度引擎</h3>
            <p>无论是复杂的函数曲线，还是精密的立体几何动点，我们都能完美渲染。2D 与 3D 无缝切换。。</p>
          </article>
        </div>

        <div class="card-grid">
          <article class="info-card feature-interactive">
            <div class="eyebrow">交互式课件</div>
            <h3>自动生成动态参数</h3>
            <p>把静态题面转成可演示的参数控制，适合课堂讲解轨迹、角度和函数变化。</p>
          </article>
          <article class="info-card feature-interactive">
            <div class="eyebrow">BYOK</div>
            <h3>API 接入</h3>
            <p>不做登录和支付，用户自行配置 Base URL、API Key 和模型名即可使用。</p>
          </article>
          <article class="info-card feature-interactive">
            <div class="eyebrow">一键导出</div>
            <h3>HTML 与 GGB指令</h3>
            <p>支持导出独立网页文件，无需环境，有浏览器就能在课堂演示。</p>
          </article>
        </div>
      </section>

      <section id="examples" class="section">
        <div class="examples-heading">
          <h2 class="section-title" style="font-size: clamp(34px, 4vw, 58px);">生成案例展示</h2>
          <p class="section-subtitle examples-subtitle">无需猜测，直接上手。点击左侧案例，体验 AI 如何精准捕捉几何逻辑。</p>
        </div>

        <ExampleShowcase />
      </section>
    </main>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <div class="site-footer-brand">
          <span class="site-footer-badge">G</span>
          <span>MathMover Studio</span>
        </div>
        <div class="site-footer-copy">© 2026 by GG</div>
      </div>
    </footer>
  </div>
</template>
