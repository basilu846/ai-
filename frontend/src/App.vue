<template>
  <router-view />
</template>

<script setup lang="ts">
// AI学院工作室管理系统 - 全局入口
</script>

<style>
/* ===== Global Design Tokens - Monet Soft Blue ===== */
:root {
  --primary: #7aa8d4;
  --primary-light: #a8c8e8;
  --primary-lighter: #c4dcf0;
  --primary-dark: #5a9ac4;
  --accent-warm: #f0c8a8;
  --text-primary: #3d5a6c;
  --text-secondary: #6b8a9a;
  --text-muted: #94b4c4;
  --glass-bg: rgba(255, 255, 255, 0.65);
  --glass-border: rgba(168, 200, 232, 0.35);
  --shadow-glow: 0 0 80px rgba(168, 200, 232, 0.15);
  --shadow-card: 0 4px 24px rgba(122, 168, 212, 0.1);
  --shadow-card-hover: 0 12px 40px rgba(122, 168, 212, 0.16);
}

/* ===== Reset & Base ===== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  width: 100%;
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: var(--text-primary);
  background: linear-gradient(155deg, #f5f8fc 0%, #eff5f9 35%, #f2f7fa 70%, #fafcfE 100%);
}

/* ===== Scrollbar ===== */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-thumb {
  background: rgba(122, 168, 212, 0.25);
  border-radius: 6px;
}
::-webkit-scrollbar-track { background: transparent; }

/* ===== Element Plus Overrides - 统一设计语言 ===== */

/* Primary Button - 蓝色渐变 + 圆角 + 阴影 */
.el-button--primary {
  --el-button-bg-color: var(--primary) !important;
  --el-button-border-color: var(--primary) !important;
  --el-button-hover-bg-color: var(--primary-dark) !important;
  --el-button-hover-border-color: var(--primary-dark) !important;
  --el-button-active-bg-color: #4a8ab8 !important;
  --el-button-active-border-color: #4a8ab8 !important;
  border-radius: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.3px !important;
  box-shadow: 0 3px 12px rgba(122, 168, 212, 0.28) !important;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;

  &:hover {
    transform: translateY(-1.5px) !important;
    box-shadow: 0 6px 20px rgba(122, 168, 212, 0.38) !important;
  }
  &:active {
    transform: translateY(0) !important;
  }
}

/* Default Button */
.el-button--default {
  border-radius: 10px !important;
  border: 1px solid var(--glass-border) !important;
  color: var(--text-secondary) !important;
  transition: all 0.25s ease !important;

  &:hover {
    border-color: var(--primary-light) !important;
    color: var(--primary-dark) !important;
    background: rgba(122, 168, 212, 0.05) !important;
  }
}

/* Input - 圆角 + 柔和阴影 */
.el-input__wrapper {
  border-radius: 12px !important;
  box-shadow: 0 2px 8px rgba(122, 168, 212, 0.08) !important;
  transition: all 0.3s ease !important;
  padding: 0 14px !important;
}
.el-input__wrapper:hover {
  box-shadow: 0 3px 12px rgba(122, 168, 212, 0.13) !important;
}
.el-input__wrapper.is-focus {
  box-shadow:
    0 0 0 3px rgba(168, 200, 232, 0.18),
    0 4px 16px rgba(122, 168, 212, 0.15) !important;
  border-color: var(--primary-light) !important;
}

/* Card - 玻璃效果 */
.el-card {
  border-radius: 20px !important;
  border: 1px solid var(--glass-border) !important;
  background: var(--glass-bg) !important;
  backdrop-filter: blur(20px) !important;
  -webkit-backdrop-filter: blur(20px) !important;
  box-shadow: var(--shadow-card) !important;
  overflow: hidden !important;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;

  &:hover {
    box-shadow: var(--shadow-card-hover) !important;
    transform: translateY(-2px);
  }
}

/* Table Header */
.el-table th.el-table__cell {
  background: rgba(168, 200, 232, 0.08) !important;
  color: var(--text-primary) !important;
  font-weight: 600 !important;
  border-bottom: 1px solid var(--glass-border) !important;
}

.el-table .el-table__row:hover > td {
  background: rgba(168, 200, 232, 0.06) !important;
}

/* Dialog - 圆角弹窗 */
.el-dialog {
  border-radius: 22px !important;
  border: 1px solid var(--glass-border) !important;
  background: rgba(255, 255, 255, 0.92) !important;
  backdrop-filter: blur(30px) !important;
  -webkit-backdrop-filter: blur(30px) !important;
  box-shadow: 0 25px 60px rgba(122, 168, 212, 0.18) !important;
}

.el-dialog__header {
  border-bottom: 1px solid var(--glass-border) !important;
  padding-bottom: 16px !important;
}

.el-dialog__title {
  font-weight: 700 !important;
  color: var(--text-primary) !important;
}

/* Tag */
.el-tag {
  border-radius: 8px !important;
  font-weight: 500 !important;
}

/* Pagination - 玻璃按钮 */
.el-pagination button, .el-pagination li {
  border-radius: 9px !important;
  min-width: 34px !important;
  height: 34px !important;
  line-height: 34px !important;
  transition: all 0.25s ease !important;
}
.el-pagination .is-active {
  background: var(--primary) !important;
  border-radius: 9px !important;
  box-shadow: 0 2px 8px rgba(122, 168, 212, 0.3) !important;
}

/* Select Dropdown */
.el-select-dropdown {
  border-radius: 14px !important;
  border: 1px solid var(--glass-border) !important;
  backdrop-filter: blur(20px) !important;
  box-shadow: 0 10px 40px rgba(122, 168, 212, 0.15) !important;
}

/* Message Box */
.el-message-box {
  border-radius: 20px !important;
  border: 1px solid var(--glass-border) !important;
  backdrop-filter: blur(24px) !important;
  box-shadow: 0 20px 50px rgba(122, 168, 212, 0.16) !important;
}

/* Message Box Buttons */
.el-message-box__btns {
  .el-button--default {
    border: 1.5px solid rgba(168, 200, 232, 0.4) !important;
    border-radius: 13px !important;
    background: rgba(168, 200, 232, 0.08) !important;
    color: var(--text-secondary) !important;
    height: 36px;
    padding: 0 20px;
    font-size: 14px;
    transition: all 0.3s ease;

    &:hover {
      border-color: var(--primary) !important;
      background: rgba(168, 200, 232, 0.15) !important;
      color: var(--primary) !important;
    }
  }
}

/* Form Label */
.el-form-item__label {
  font-weight: 600 !important;
  color: var(--text-primary) !important;
  font-size: 13px !important;
}

/* Checkbox */
.el-checkbox__inner {
  border-radius: 5px !important;
  border-color: var(--glass-border) !important;
}
.el-checkbox__input.is-checked .el-checkbox__inner {
  background: var(--primary) !important;
  border-color: var(--primary) !important;
}

/* Link Button - 表格操作按钮加大 */
.el-button.is-link {
  padding: 10px 18px !important;
  font-size: 14px !important;
  font-weight: 600 !important;
  border-radius: 8px !important;
  min-width: 60px;

  &.el-button--primary {
    color: var(--primary-dark) !important;

    &:hover {
      color: #4a8ab8 !important;
      background-color: rgba(122,168,212,0.08) !important;
    }
  }

  &.el-button--danger {
    color: #f56c6c !important;

    &:hover {
      color: #e04a4a !important;
      background-color: rgba(245,108,108,0.08) !important;
    }
  }

  &.el-button--warning {
    color: #e6a23c !important;

    &:hover {
      color: #c88a1f !important;
      background-color: rgba(230,162,60,0.08) !important;
    }
  }

  &.el-button--success {
    color: #67c23a !important;

    &:hover {
      color: #4a9c2a !important;
      background-color: rgba(103,194,58,0.08) !important;
    }
  }

  &.el-button--info {
    color: #909399 !important;

    &:hover {
      color: #606266 !important;
      background-color: rgba(144,147,153,0.08) !important;
    }
  }
}
</style>
