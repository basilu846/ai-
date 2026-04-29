<template>
  <div class="achievement-wall">
    <div class="page-header">
      <div class="header-left">
        <h2>成果展示墙</h2>
        <p>展示工作室的优秀成果和荣誉</p>
      </div>
      <el-button type="primary" @click="showCreateDialog = true" v-if="!isStudent" class="publish-btn">
        <el-icon><Plus /></el-icon>发布成果
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filterParams">
        <el-form-item label="类别">
          <el-select v-model="filterParams.category" placeholder="请选择" clearable>
            <el-option label="项目成果" value="project" /><el-option label="竞赛获奖" value="competition" />
            <el-option label="论文专利" value="paper" /><el-option label="专利" value="patent" /><el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filterParams.keyword" placeholder="搜索标题" clearable />
        </el-form-item>
        <el-form-item><el-button type="primary" @click="loadData">搜索</el-button></el-form-item>
      </el-form>
    </el-card>

    <div class="achievement-grid" v-loading="loading">
      <el-empty v-if="!loading && tableData.length === 0" description="暂无成果" />
      <el-card v-for="(item, index) in tableData" :key="item.id" class="achievement-card" shadow="hover"
        @click="viewDetail(item)" :style="{ animationDelay: `${index * 0.06}s` }">
        <div class="card-cover">
          <img v-if="item.cover_image" :src="item.cover_image" alt="cover" />
          <div v-else class="default-cover"><el-icon size="48"><Picture /></el-icon></div>
        </div>
        <div class="card-content">
          <h3 class="card-title">{{ item.title }}</h3>
          <div class="card-meta">
            <el-tag size="small" class="category-tag">{{ getCategoryText(item.category) }}</el-tag>
            <span class="view-count"><el-icon><View /></el-icon> {{ item.view_count }}</span>
          </div>
          <p class="card-studio">{{ item.studio_name }}</p>
          <p class="card-authors" v-if="item.author_names">{{ item.author_names }}</p>
          <p class="card-result" v-if="item.result">{{ item.result }}</p>
        </div>
      </el-card>
    </div>

    <el-pagination class="pagination" background layout="total, prev, pager, next"
      :total="total" v-model:current-page="filterParams.page" :page-size="filterParams.size" @current-change="loadData" />

    <el-dialog v-model="showCreateDialog" :title="editingAchievement ? '编辑成果' : '发布成果'" width="600px" class="edit-dialog">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="所属工作室" required>
          <el-select v-model="formData.studio_id" placeholder="请选择工作室" style="width:100%"><el-option v-for="s in myStudios" :key="s.id" :label="s.name" :value="s.id" /></el-select>
        </el-form-item>
        <el-form-item label="成果标题" required><el-input v-model="formData.title" placeholder="请输入标题" /></el-form-item>
        <el-form-item label="类别"><el-select v-model="formData.category">
          <el-option label="项目成果" value="project" /><el-option label="竞赛获奖" value="competition" />
          <el-option label="论文" value="paper" /><el-option label="专利" value="patent" /><el-option label="其他" value="other" />
        </el-select></el-form-item>
        <el-form-item label="成果描述"><el-input v-model="formData.description" type="textarea" rows="3" /></el-form-item>
        <el-form-item label="作者姓名"><el-input v-model="formData.author_names" placeholder="多人以逗号分隔" /></el-form-item>
        <el-form-item label="获奖结果"><el-input v-model="formData.result" placeholder="请输入获奖情况" /></el-form-item>
        <el-form-item label="封面图片"><el-input v-model="formData.cover_image" placeholder="图片URL" /></el-form-item>
        <el-form-item label="状态"><el-select v-model="formData.status">
          <el-option label="草稿" value="draft" /><el-option label="已发布" value="published" /><el-option label="已归档" value="archived" />
        </el-select></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showDetailDialog" title="成果详情" width="700px" class="detail-dialog">
      <div class="detail-content" v-if="currentAchievement">
        <img v-if="currentAchievement.cover_image" :src="currentAchievement.cover_image" class="detail-cover" />
        <h2>{{ currentAchievement.title }}</h2>
        <div class="detail-meta"><el-tag>{{ getCategoryText(currentAchievement.category) }}</el-tag><span>{{ currentAchievement.studio_name }}</span><span>浏览 {{ currentAchievement.view_count }}</span></div>
        <div class="detail-section" v-if="currentAchievement.author_names"><h4>作者</h4><p>{{ currentAchievement.author_names }}</p></div>
        <div class="detail-section" v-if="currentAchievement.result"><h4>获奖结果</h4><p>{{ currentAchievement.result }}</p></div>
        <div class="detail-section" v-if="currentAchievement.description"><h4>成果描述</h4><p>{{ currentAchievement.description }}</p></div>
      </div>
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
        <el-button type="primary" @click="editAchievement" v-if="!isStudent">编辑</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getAchievementList, createAchievement, updateAchievement, getAchievement } from '@/api/achievement'
import { getMyStudios } from '@/api/studio'
import { Picture, View, Plus } from '@element-plus/icons-vue'

const userStore = useUserStore(); const isStudent = computed(() => userStore.isStudent)
const loading = ref(false); const tableData = ref<any[]>([]); const total = ref(0); const myStudios = ref<any[]>([])
const filterParams = ref({ category: undefined as string|undefined, keyword: undefined as string|undefined, page: 1, size: 12 })
const showCreateDialog = ref(false); const editingAchievement = ref<any>(null)
const formData = ref({ studio_id: undefined as number|undefined, title:'', description:'', category:'project', cover_image:'', author_names:'', result:'', status:'published' })
const showDetailDialog = ref(false); const currentAchievement = ref<any>(null)

onMounted(() => { loadMyStudios(); loadData() })

async function loadMyStudios() { try { const res = await getMyStudios(); myStudios.value = res.data || [] } catch(e){console.error(e)} }
async function loadData() {
  loading.value = true
  try { 
    const res = await getAchievementList(filterParams.value)
    // 兼容后端返回格式: res.data 可能直接是数组或包含 items/total
    const responseData = res.data || {}
    tableData.value = Array.isArray(responseData) ? responseData : (responseData.items || [])
    total.value = responseData.total || (Array.isArray(responseData) ? responseData.length : 0)
  } catch(e) {
    console.error('加载成果列表失败', e)
    ElMessage.error('加载成果列表失败')
  }
  finally{ loading.value = false }
}
function getCategoryText(c: string) { const m:Record<string,string>={project:'项目成果',competition:'竞赛获奖',paper:'论文',patent:'专利',other:'其他'}; return m[c]||c }
async function viewDetail(item:any) { 
  try { 
    const res = await getAchievement(item.id)
    currentAchievement.value = res.data || item  // fallback to list data
    showDetailDialog.value=true 
  } catch(e){ 
    console.error('获取成果详情失败', e)
    // fallback: 使用列表中的数据
    currentAchievement.value = item
    showDetailDialog.value=true
  }
}
function editAchievement(){if(!currentAchievement.value)return;editingAchievement.value=currentAchievement.value;formData.value={studio_id:currentAchievement.value.studio_id,title:currentAchievement.value.title,description:currentAchievement.value.description,category:currentAchievement.value.category,cover_image:currentAchievement.value.cover_image,author_names:currentAchievement.value.author_names,result:currentAchievement.value.result,status:currentAchievement.value.status};showDetailDialog.value=false;showCreateDialog.value=true}
async function submitForm(){try{if(editingAchievement.value){await updateAchievement(editingAchievement.value.id,formData.value);ElMessage.success('更新成功')}else{await createAchievement(formData.value);ElMessage.success('发布成功')}showCreateDialog.value=false;loadData()}catch(e){console.error(e)}}
</script>

<style scoped lang="scss">
.achievement-wall {
  padding: 24px; min-height: calc(100vh - 120px); position: relative;
  .page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;
    .header-left { h2 { font-size: 26px; font-weight: 700; background: linear-gradient(135deg, #5a9ac4, #7aa8d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0 0 6px; } p { color: #7a8b9a; margin: 0; font-size: 14px; } }
    .publish-btn { border-radius: 11px !important; }
  }
}

.filter-card { margin-bottom: 20px; border-radius: 18px !important; border: 1px solid rgba(122,168,212,0.22) !important; background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(20px); box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  :deep(.el-input__wrapper) { border-radius: 12px; box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15); &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); } }
}

.achievement-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }

.achievement-card {
  cursor: pointer; border-radius: 18px !important; border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.35s cubic-bezier(.4,0,.2,1); animation: cardFadeIn 0.5s ease-out both; overflow: hidden;
  &:hover { transform: translateY(-5px); box-shadow: 0 12px 36px rgba(122,168,212,0.18); border-color: rgba(122,168,212,0.35) !important; }

  .card-cover { height: 160px; overflow: hidden; background: linear-gradient(135deg, #e8f0f8, #f0f6fc);
    img { width: 100%; height: 100%; object-fit: cover; }
    .default-cover { height: 100%; display: flex; align-items: center; justify-content: center; color: #b0c8dc; }
  }

  .card-content { padding: 14px;
    .card-title { margin: 0 0 8px; font-size: 15px; font-weight: 600; color: #3a5070; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .card-meta { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;
      .category-tag { border-radius: 8px !important; }
      .view-count { display: flex; align-items: center; gap: 4px; color: #7a8b9a; font-size: 12px; }
    }
    .card-studio { margin: 4px 0; font-size: 13px; color: #6b8a9a; }
    .card-authors, .card-result { margin: 4px 0; font-size: 12px; color: #94b4c4; }
  }
}

.pagination { margin-top: 24px; display: flex; justify-content: center;
  :deep(.el-pagination .is-active) { background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; box-shadow: 0 3px 10px rgba(122,168,212,0.35); border-radius: 9px; }
}

.edit-dialog, .detail-dialog {
  :deep(.el-dialog) { border-radius: 20px; backdrop-filter: blur(30px); background: rgba(255,255,255,0.95); border: 1px solid rgba(122,168,212,0.2);
    .el-dialog__header { border-bottom: 1px solid rgba(122,168,212,0.1); .el-dialog__title { color: #3a5070; font-weight: 700; } }
  }
}

.detail-content { animation: cardFadeIn 0.35s ease-out both;
  .detail-cover { width: 100%; max-height: 300px; object-fit: cover; margin-bottom: 16px; border-radius: 12px; }
  h2 { margin: 0 0 14px; color: #3a5070; font-weight: 700; font-size: 20px; }
  .detail-meta { display: flex; align-items: center; gap: 15px; margin-bottom: 18px; color: #7a8b9a; font-size: 14px; .el-tag { border-radius: 8px !important; } }
  .detail-section { margin-bottom: 14px; h4 { margin: 0 0 6px; color: #4a6080; font-weight: 600; font-size: 14px; } p { margin: 0; color: #5a6878; line-height: 1.6; font-size: 14px; } }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; border: none !important;
  border-radius: 11px !important; box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  color: #fff !important;
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
}
.el-tag { border-radius: 8px !important; }

@keyframes cardFadeIn { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
</style>
