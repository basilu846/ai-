<template>
  <div class="equipment-management">
    <div class="page-header">
      <h2>设备管理</h2>
      <el-button type="primary" @click="showCreateDialog = true" v-if="!isStudent">
        <el-icon><Plus /></el-icon>添加设备
      </el-button>
    </div>

    <!-- 筛选 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="filterParams">
        <el-form-item label="类别">
          <el-select v-model="filterParams.category" placeholder="请选择" clearable>
            <el-option label="电脑" value="computer" />
            <el-option label="打印机" value="printer" />
            <el-option label="测量仪器" value="measuring" />
            <el-option label="实验设备" value="experimental" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterParams.status" placeholder="请选择" clearable>
            <el-option label="可用" value="available" />
            <el-option label="使用中" value="in_use" />
            <el-option label="维护中" value="maintenance" />
            <el-option label="已报废" value="scrapped" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 设备列表 -->
    <el-table :data="tableData" stripe v-loading="loading">
      <el-table-column prop="name" label="设备名称" />
      <el-table-column prop="studio_name" label="所属工作室" />
      <el-table-column prop="category" label="类别" width="100">
        <template #default="{ row }">
          <el-tag size="small">{{ getCategoryText(row.category) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="model" label="型号" />
      <el-table-column prop="location" label="位置" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280">
        <template #default="{ row }">
          <span class="action-buttons">
            <el-button size="small" class="action-btn" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" class="action-btn" @click="reserveEquipment(row)" v-if="row.status === 'available'">预约</el-button>
            <el-button size="small" class="action-btn" @click="editEquipment(row)" v-if="!isStudent">编辑</el-button>
          </span>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination class="pagination" background layout="total, prev, pager, next"
      :total="total" v-model:current-page="filterParams.page" :page-size="filterParams.size" @current-change="loadData" />

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="showCreateDialog" :title="editingEquipment ? '编辑设备' : '添加设备'" width="500px">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="设备名称" required>
          <el-input v-model="formData.name" />
        </el-form-item>
        <el-form-item label="所属工作室" required>
          <el-select v-model="formData.studio_id" placeholder="请选择">
            <el-option v-for="s in myStudios" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类别">
          <el-select v-model="formData.category">
            <el-option label="电脑" value="computer" />
            <el-option label="打印机" value="printer" />
            <el-option label="测量仪器" value="measuring" />
            <el-option label="实验设备" value="experimental" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="型号">
          <el-input v-model="formData.model" />
        </el-form-item>
        <el-form-item label="序列号">
          <el-input v-model="formData.serial_number" />
        </el-form-item>
        <el-form-item label="存放位置">
          <el-input v-model="formData.location" />
        </el-form-item>
        <el-form-item label="设备描述">
          <el-input v-model="formData.description" type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="formData.status">
            <el-option label="可用" value="available" />
            <el-option label="使用中" value="in_use" />
            <el-option label="维护中" value="maintenance" />
            <el-option label="已报废" value="scrapped" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="设备详情" width="500px">
      <el-descriptions :column="2" border v-if="currentEquipment">
        <el-descriptions-item label="设备名称">{{ currentEquipment.name }}</el-descriptions-item>
        <el-descriptions-item label="类别">{{ getCategoryText(currentEquipment.category) }}</el-descriptions-item>
        <el-descriptions-item label="型号">{{ currentEquipment.model || '-' }}</el-descriptions-item>
        <el-descriptions-item label="序列号">{{ currentEquipment.serial_number || '-' }}</el-descriptions-item>
        <el-descriptions-item label="存放位置">{{ currentEquipment.location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentEquipment.status)">{{ getStatusText(currentEquipment.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="所属工作室" :span="2">{{ currentEquipment.studio_name }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ currentEquipment.description || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
        <el-button type="primary" @click="reserveEquipment(currentEquipment)" v-if="currentEquipment?.status === 'available'">预约</el-button>
      </template>
    </el-dialog>

    <!-- 预约对话框 -->
    <el-dialog v-model="showReserveDialog" title="预约设备" width="450px">
      <el-form :model="reserveForm" label-width="100px">
        <el-form-item label="设备名称">
          <span>{{ currentEquipment?.name }}</span>
        </el-form-item>
        <el-form-item label="预约时间" required>
          <el-date-picker v-model="reserveForm.start_time" type="datetime" placeholder="开始时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束时间" required>
          <el-date-picker v-model="reserveForm.end_time" type="datetime" placeholder="结束时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="使用目的">
          <el-input v-model="reserveForm.purpose" type="textarea" rows="3" placeholder="请输入使用目的" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showReserveDialog = false">取消</el-button>
        <el-button type="primary" @click="submitReservation">提交预约</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getEquipmentList, createEquipment, updateEquipment, getEquipment, createReservation } from '@/api/equipment'
import { sendGroupMessage } from '@/api/announcement'
import { getMyStudios } from '@/api/studio'

const userStore = useUserStore()
const isStudent = computed(() => userStore.isStudent)

const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const myStudios = ref<any[]>([])

const filterParams = ref({
  category: undefined as string | undefined,
  status: undefined as string | undefined,
  page: 1,
  size: 10
})

const showCreateDialog = ref(false)
const editingEquipment = ref<any>(null)
const formData = ref({
  studio_id: undefined as number | undefined,
  name: '',
  category: 'other',
  model: '',
  serial_number: '',
  location: '',
  description: '',
  status: 'available'
})

const showDetailDialog = ref(false)
const currentEquipment = ref<any>(null)

const showReserveDialog = ref(false)
const reserveForm = ref({
  start_time: '',
  end_time: '',
  purpose: ''
})

onMounted(() => {
  loadMyStudios()
  loadData()
})

async function loadMyStudios() {
  try {
    const res = await getMyStudios()
    myStudios.value = res.data || []
  } catch (e) { console.error(e) }
}

async function loadData() {
  loading.value = true
  try {
    const res = await getEquipmentList(filterParams.value)
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function getCategoryText(category: string) {
  const map: Record<string, string> = { computer: '电脑', printer: '打印机', measuring: '测量仪器', experimental: '实验设备', other: '其他' }
  return map[category] || category
}

function getStatusType(status: string) {
  const map: Record<string, string> = { available: 'success', in_use: 'warning', maintenance: 'info', scrapped: 'danger' }
  return map[status] || 'info'
}

function getStatusText(status: string) {
  const map: Record<string, string> = { available: '可用', in_use: '使用中', maintenance: '维护中', scrapped: '已报废' }
  return map[status] || status
}

function viewDetail(row: any) {
  currentEquipment.value = row
  showDetailDialog.value = true
}

function editEquipment(row: any) {
  editingEquipment.value = row
  formData.value = {
    studio_id: row.studio_id, name: row.name, category: row.category,
    model: row.model, serial_number: row.serial_number, location: row.location,
    description: row.description, status: row.status
  }
  showDetailDialog.value = false
  showCreateDialog.value = true
}

function reserveEquipment(row: any) {
  currentEquipment.value = row
  showDetailDialog.value = false
  showReserveDialog.value = true
}

async function submitForm() {
  try {
    if (editingEquipment.value) {
      await updateEquipment(editingEquipment.value.id, formData.value)
      ElMessage.success('更新成功')
    } else {
      const res = await createEquipment(formData.value)
      ElMessage.success('添加成功')
      // 发送通知给学生
      if (res.code === 200) {
        try {
          await sendGroupMessage({
            title: `【设备】${formData.value.name}`,
            content: `设备名称：${formData.value.name}\n型号：${formData.value.model || '无'}\n位置：${formData.value.location || '无'}`,
            type: 'notice'
          })
        } catch (e) {
          console.error('发送通知失败:', e)
        }
      }
    }
    showCreateDialog.value = false
    loadData()
  } catch (e) { console.error(e) }
}

async function submitReservation() {
  if (!reserveForm.value.start_time || !reserveForm.value.end_time) {
    ElMessage.warning('请选择预约时间')
    return
  }
  try {
    await createReservation({
      equipment_id: currentEquipment.value.id,
      start_time: reserveForm.value.start_time,
      end_time: reserveForm.value.end_time,
      purpose: reserveForm.value.purpose
    })
    ElMessage.success('预约成功')
    showReserveDialog.value = false
    loadData()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '预约失败')
  }
}
</script>

<style scoped lang="scss">
.equipment-management {
  padding: 24px;
  min-height: calc(100vh - 120px);
  position: relative;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  h2 {
    font-size: 26px;
    font-weight: 700;
    background: linear-gradient(135deg, #5a9ac4, #7aa8d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 6px;
  }

  p { color: #7a8b9a; margin: 0; font-size: 14px; }
}

.el-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 36px rgba(122,168,212,0.18), 0 4px 12px rgba(0,0,0,0.06);
    border-color: rgba(122,168,212,0.35) !important;
  }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  border: none !important;
  border-radius: 11px !important;
  box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  transition: all 0.3s ease;
  color: #fff !important;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(122,168,212,0.45);
  }
}

.filter-card {
  margin-bottom: 20px;

  :deep(.el-input__wrapper) {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
    transition: all 0.3s ease;

    &:focus-within {
      box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3);
    }
  }
}

:deep(.el-table) {
  border-radius: 13px;
  overflow: hidden;

  th.el-table__cell {
    background: linear-gradient(135deg, #e8f0f8, #f0f6fc) !important;
    color: #4a6080;
    font-weight: 600;
  }

  .el-table__row {
    transition: background-color 0.25s ease;

    &:hover > td { background-color: rgba(122,168,212,0.06) !important; }
  }

  .el-button--primary.is-link,
  .el-button--primary.el-button--link,
  .el-button--link.el-button--primary {
    color: #fff !important;
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    padding: 6px 12px;
    border-radius: 6px;
  }
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

:deep(.el-pagination) {
  .is-active {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    box-shadow: 0 3px 10px rgba(122,168,212,0.35);
  }
}

:deep(.el-dialog) {
  border-radius: 20px;
  border: 1px solid rgba(122,168,212,0.2);
  backdrop-filter: blur(30px);
  background: rgba(255,255,255,0.95);

  .el-dialog__header {
    border-bottom: 1px solid rgba(122,168,212,0.1);

    .el-dialog__title {
      color: #3a5070;
      font-weight: 700;
      font-size: 18px;
    }
  }

  .el-dialog__body { padding: 24px; }
  .el-dialog__footer { padding: 16px 24px; border-top: 1px solid rgba(122,168,212,0.08); }
}

.el-tag { border-radius: 8px !important; }

.action-buttons {
  display: flex;
  align-items: center;
  gap: 8px;
}

.action-btn {
  color: #fff !important;
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  border: none !important;
  border-radius: 6px !important;
  padding: 6px 14px !important;
  font-size: 13px !important;
}

.danger-btn {
  color: #fff !important;
  background: #f56c6c !important;
  border: none !important;
  border-radius: 6px !important;
  padding: 6px 14px !important;
  font-size: 13px !important;
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>