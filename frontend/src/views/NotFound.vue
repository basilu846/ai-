<template>
  <div class="not-found">
    <!-- 装饰背景 -->
    <div class="bg-decoration">
      <div class="blob blob-1"></div>
      <div class="blob blob-2"></div>
    </div>

    <div class="content">
      <div class="error-code">404</div>
      <div class="error-icon"><el-icon :size="42"><WarningFilled /></el-icon></div>
      <h2>抱歉，您访问的页面不存在</h2>
      <p>页面可能已被移动、删除或您输入了错误的地址</p>
      <el-button type="primary" size="large" @click="goHome" class="home-btn">
        <el-icon><HomeFilled /></el-icon>返回首页
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { WarningFilled, HomeFilled } from '@element-plus/icons-vue'

const router = useRouter()

function goHome() {
  router.push({ name: 'Dashboard' })
}
</script>

<style scoped lang="scss">
.not-found {
  width: 100%; height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #e8f0f8 0%, #f0f6fc 40%, #f5f8fc 70%, #fafcfe 100%);
  position: relative; overflow: hidden;

  .bg-decoration { position: absolute; inset: 0; pointer-events: none;
    .blob { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.4; animation: floatBlob 8s ease-in-out infinite; }
    .blob-1 { width: 380px; height: 380px; background: radial-gradient(circle, rgba(122,168,212,0.35), transparent 70%); top: -80px; right: -80px; }
    .blob-2 { width: 300px; height: 300px; background: radial-gradient(circle, rgba(196,220,240,0.38), transparent 70%); bottom: -60px; left: -60px; animation-delay: -4s; }
  }
  @keyframes floatBlob { 0%, 100% { transform: translate(0, 0) scale(1); } 33% { transform: translate(-25px, 15px) scale(1.05); } 66% { transform: translate(20px, -15px) scale(0.95); } }
}

.content {
  text-align: center; position: relative; z-index: 1;
  .error-icon { color: #e6a23c; margin-bottom: 16px; }
  .error-code {
    font-size: 110px; font-weight: 800; background: linear-gradient(135deg, #7aa8d4, #a8c8e8, #c4dcf0);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1; margin: 0;
    text-shadow: 0 8px 32px rgba(122, 168, 212, 0.15);
  }
  h2 { font-size: 22px; font-weight: 600; color: #3a5070; margin: 12px 0 8px; }
  p { font-size: 15px; color: #7a8b9a; margin: 0 0 28px; max-width: 360px; line-height: 1.6; }
  .home-btn {
    border-radius: 13px !important; padding: 12px 32px; font-size: 15px;
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; border: none !important;
    box-shadow: 0 6px 24px rgba(122, 168, 212, 0.35);
    transition: all 0.35s cubic-bezier(.4, 0, .2, 1);
    &:hover { transform: translateY(-3px); box-shadow: 0 10px 32px rgba(122, 168, 212, 0.48); }
  }
}
</style>
