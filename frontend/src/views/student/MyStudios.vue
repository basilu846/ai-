<template>
  <div class="my-studios">
    <div class="page-header">
      <h2>我的工作室</h2>
    </div>

    <div class="studio-list" v-loading="loading">
      <el-empty v-if="!loading && studios.length === 0" description="暂未加入任何工作室" />

      <el-card
        v-for="studio in studios"
        :key="studio.id"
        class="studio-card"
        shadow="hover"
      >
        <template #header>
          <div class="card-header">
            <span class="studio-name">{{ studio.name }}</span>
            <el-tag type="success">{{ studio.major }}</el-tag>
          </div>
        </template>

        <div class="studio-info">
          <p><strong>负责人：</strong>{{ studio.teacher_name }}</p>
          <p><strong>我的角色：</strong>
            <el-tag size="small" :type="studio.role === 'teacher' ? 'warning' : 'success'">
              {{ studio.role === 'teacher' ? '负责人' : '成员' }}
            </el-tag>
          </p>
          <p v-if="studio.joined_at"><strong>加入时间：</strong>{{ formatDate(studio.joined_at) }}</p>
        </div>

        <template #footer>
          <el-button type="primary" size="small" @click="viewProjects(studio)">
            查看项目
          </el-button>
        </template>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getMyStudios } from '@/api/studio'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const studios = ref<any[]>([])

function formatDate(dateStr: string) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

async function fetchData() {
  loading.value = true
  try {
    const res = await getMyStudios()
    if (res.code === 200) {
      studios.value = res.data || []
    }
  } catch (error) {
    console.error('获取工作室列表失败', error)
    ElMessage.error('获取工作室列表失败')
  } finally {
    loading.value = false
  }
}

function viewProjects(studio: any) {
  router.push({ name: 'ProjectList', query: { studio_id: studio.id } })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.my-studios {
  padding: 24px;
  min-height: calc(100vh - 120px);
  background: linear-gradient(135deg, #eef5fb 0%, #f0f4f8 50%, #f5f8fc 100%);

  .page-header {
    margin-bottom: 24px;

    h2 {
      font-size: 26px;
      font-weight: 700;
      background: linear-gradient(135deg, #5a9ac4, #7aa8d4);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
  }

  .studio-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: 20px;

    .el-card {
      border-radius: 18px !important;
      border: 1px solid rgba(122,168,212,0.22) !important;
      background: rgba(255,255,255,0.72) !important;
      backdrop-filter: blur(20px);
      box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
      transition: all 0.35s cubic-bezier(.4,0,.2,1);
      &:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 36px rgba(122,168,212,0.18);
        border-color: rgba(122,168,212,0.35) !important;
      }
    }

    .studio-card {
      animation: cardFadeIn 0.5s ease-out both;

      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;

        .studio-name {
          font-size: 18px;
          font-weight: 700;
          color: #3a6080;
        }
      }

      .studio-info {
        p {
          margin: 8px 0;
          color: #5a7090;
          font-size: 14px;

          strong {
            color: #4a6890;
          }
        }
      }

      :deep(.el-card__footer) {
        padding: 12px 20px;
        border-top: 1px solid rgba(122,168,212,0.12);
      }

      .el-button--primary {
        background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
        border: none !important;
        border-radius: 11px !important;
        box-shadow: 0 4px 14px rgba(122,168,212,0.35);
        transition: all 0.3s ease;
        color: #fff !important;
        &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
      }
    }
  }

  .el-tag {
    border-radius: 8px !important;
  }
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
