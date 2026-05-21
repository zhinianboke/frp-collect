<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">数据字典管理</h1>
    </div>

    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="字典代码">
          <el-input v-model="searchForm.dict_code" placeholder="请输入字典代码" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item label="字典名称">
          <el-input v-model="searchForm.dict_name" placeholder="请输入字典名称" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="success" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            添加字典
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 数据字典列表 -->
    <div class="table-container">
      <el-table
        v-loading="loading"
        :data="dictList"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无数据字典" />
        </template>
        <el-table-column prop="dict_code" label="字典代码" width="200" />
        <el-table-column prop="dict_name" label="字典名称" width="180" />
        <el-table-column prop="create_user" label="创建人" width="120" />
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="info" size="small" @click="handleViewItems(row)">
              明细
            </el-button>
            <!-- 禁用数据字典的编辑和删除功能 -->
            <!-- <el-button type="warning" size="small" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)">
              删除
            </el-button> -->
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadDataDicts"
          @current-change="loadDataDicts"
        />
      </div>
    </div>

    <!-- 数据字典编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑数据字典' : '添加数据字典'"
      width="500px"
      @close="resetForm"
    >
      <el-form
        ref="dictFormRef"
        :model="dictForm"
        :rules="dictRules"
        label-width="100px"
      >
        <el-form-item label="字典代码" prop="dict_code">
          <el-input v-model="dictForm.dict_code" :disabled="isEdit" placeholder="请输入字典代码" />
        </el-form-item>
        <el-form-item label="字典名称" prop="dict_name">
          <el-input v-model="dictForm.dict_name" placeholder="请输入字典名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">
          {{ isEdit ? '更新' : '添加' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 数据字典明细对话框 -->
    <el-dialog
      v-model="itemsDialogVisible"
      :title="`${selectedDict?.dict_name} - 明细管理`"
      width="800px"
      @close="resetItemsDialog"
    >
      <div class="items-header">
        <el-button type="primary" @click="handleAddItem">
          <el-icon><Plus /></el-icon>
          添加明细
        </el-button>
      </div>
      
      <el-table
        v-loading="itemsLoading"
        :data="itemsList"
        stripe
        style="width: 100%; margin-top: 10px"
      >
        <template #empty>
          <el-empty description="暂无明细数据" />
        </template>
        <el-table-column prop="item_code" label="字典Code" width="150" />
        <el-table-column prop="item_value" label="字典值" />
        <el-table-column prop="order_no" label="顺序" width="80" />
        <el-table-column prop="create_user" label="创建人" width="100" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <!-- 禁用数据字典明细的编辑和删除功能，只保留添加功能 -->
            <!-- <el-button type="warning" size="small" @click="handleEditItem(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="handleDeleteItem(row)">
              删除
            </el-button> -->
            <span class="no-operation">不可操作</span>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 明细编辑对话框 -->
    <el-dialog
      v-model="itemDialogVisible"
      :title="isEditItem ? '编辑明细' : '添加明细'"
      width="400px"
      @close="resetItemForm"
    >
      <el-form
        ref="itemFormRef"
        :model="itemForm"
        :rules="itemRules"
        label-width="80px"
      >
        <el-form-item label="字典Code" prop="item_code">
          <el-input v-model="itemForm.item_code" :disabled="isEditItem" placeholder="请输入字典Code" />
        </el-form-item>
        <el-form-item label="字典值" prop="item_value">
          <el-input v-model="itemForm.item_value" placeholder="请输入字典值" />
        </el-form-item>
        <el-form-item label="顺序" prop="order_no">
          <el-input-number v-model="itemForm.order_no" :min="0" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="itemDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveItem" :loading="itemSaving">
          {{ isEditItem ? '更新' : '添加' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import {
  getDataDicts, createDataDict, updateDataDict, deleteDataDict,
  getDataDictItems, createDataDictItem, updateDataDictItem, deleteDataDictItem
} from '@/api/datadict'

// 响应式数据
const loading = ref(false)
const saving = ref(false)
const itemsLoading = ref(false)
const itemSaving = ref(false)
const dictList = ref([])
const itemsList = ref([])
const dialogVisible = ref(false)
const itemsDialogVisible = ref(false)
const itemDialogVisible = ref(false)
const isEdit = ref(false)
const isEditItem = ref(false)
const selectedDict = ref(null)

// 搜索表单
const searchForm = reactive({
  dict_code: '',
  dict_name: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 数据字典表单
const dictForm = reactive({
  dict_code: '',
  dict_name: ''
})

// 明细表单
const itemForm = reactive({
  item_code: '',
  item_value: '',
  order_no: 0
})

// 表单验证规则
const dictRules = {
  dict_code: [{ required: true, message: '请输入字典代码', trigger: 'blur' }],
  dict_name: [{ required: true, message: '请输入字典名称', trigger: 'blur' }]
}

const itemRules = {
  item_code: [{ required: true, message: '请输入字典Code', trigger: 'blur' }],
  item_value: [{ required: true, message: '请输入字典值', trigger: 'blur' }]
}

// 加载数据字典列表
const loadDataDicts = async () => {
  try {
    loading.value = true

    const params = {
      dict_code: searchForm.dict_code || undefined,
      dict_name: searchForm.dict_name || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    }

    const response = await getDataDicts(params)

    if (response && response.items) {
      dictList.value = response.items
      pagination.total = response.total || 0
    } else {
      dictList.value = []
      pagination.total = 0
    }
  } catch (error: any) {
    console.error('加载数据字典列表失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '加载数据字典列表失败'
    ElMessage.error(errorMsg)
    dictList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadDataDicts()
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    dict_code: '',
    dict_name: ''
  })
  pagination.page = 1
  loadDataDicts()
}

// 添加数据字典
const handleAdd = () => {
  isEdit.value = false
  dialogVisible.value = true
}

// 编辑数据字典
const handleEdit = (dict: any) => {
  isEdit.value = true
  Object.assign(dictForm, {
    dict_code: dict.dict_code,
    dict_name: dict.dict_name
  })
  dialogVisible.value = true
}

// 保存数据字典
const handleSave = async () => {
  try {
    saving.value = true

    const dictData = {
      dict_code: dictForm.dict_code,
      dict_name: dictForm.dict_name
    }

    if (isEdit.value) {
      await updateDataDict(dictForm.dict_code, { dict_name: dictForm.dict_name })
      ElMessage.success('数据字典更新成功')
    } else {
      await createDataDict(dictData)
      ElMessage.success('数据字典添加成功')
    }

    dialogVisible.value = false
    loadDataDicts()
  } catch (error: any) {
    console.error('保存数据字典失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '保存数据字典失败'
    ElMessage.error(errorMsg)
  } finally {
    saving.value = false
  }
}

// 删除数据字典
const handleDelete = async (dict: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除数据字典"${dict.dict_name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteDataDict(dict.dict_code)
    ElMessage.success('数据字典删除成功')
    loadDataDicts()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除数据字典失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '删除数据字典失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 查看明细
const handleViewItems = async (dict: any) => {
  selectedDict.value = dict
  itemsDialogVisible.value = true
  await loadDataDictItems()
}

// 加载数据字典明细
const loadDataDictItems = async () => {
  if (!selectedDict.value) return

  try {
    itemsLoading.value = true
    const response = await getDataDictItems(selectedDict.value.dict_code)
    
    if (response && response.items) {
      itemsList.value = response.items
    } else {
      itemsList.value = []
    }
  } catch (error: any) {
    console.error('加载数据字典明细失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '加载数据字典明细失败'
    ElMessage.error(errorMsg)
    itemsList.value = []
  } finally {
    itemsLoading.value = false
  }
}

// 添加明细
const handleAddItem = () => {
  isEditItem.value = false
  itemDialogVisible.value = true
}

// 编辑明细
const handleEditItem = (item: any) => {
  isEditItem.value = true
  Object.assign(itemForm, {
    item_code: item.item_code,
    item_value: item.item_value,
    order_no: item.order_no
  })
  itemDialogVisible.value = true
}

// 保存明细
const handleSaveItem = async () => {
  if (!selectedDict.value) return

  try {
    itemSaving.value = true

    const itemData = {
      item_code: itemForm.item_code,
      item_value: itemForm.item_value,
      order_no: itemForm.order_no
    }

    if (isEditItem.value) {
      await updateDataDictItem(selectedDict.value.dict_code, itemForm.item_code, {
        item_value: itemForm.item_value,
        order_no: itemForm.order_no
      })
      ElMessage.success('明细更新成功')
    } else {
      await createDataDictItem(selectedDict.value.dict_code, itemData)
      ElMessage.success('明细添加成功')
    }

    itemDialogVisible.value = false
    loadDataDictItems()
  } catch (error: any) {
    console.error('保存明细失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '保存明细失败'
    ElMessage.error(errorMsg)
  } finally {
    itemSaving.value = false
  }
}

// 删除明细
const handleDeleteItem = async (item: any) => {
  if (!selectedDict.value) return

  try {
    await ElMessageBox.confirm(
      `确定要删除明细"${item.item_value}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteDataDictItem(selectedDict.value.dict_code, item.item_code)
    ElMessage.success('明细删除成功')
    loadDataDictItems()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除明细失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '删除明细失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(dictForm, {
    dict_code: '',
    dict_name: ''
  })
}

// 重置明细对话框
const resetItemsDialog = () => {
  selectedDict.value = null
  itemsList.value = []
}

// 重置明细表单
const resetItemForm = () => {
  Object.assign(itemForm, {
    item_code: '',
    item_value: '',
    order_no: 0
  })
}

// 初始化
onMounted(() => {
  loadDataDicts()
})
</script>

<style scoped>
.items-header {
  margin-bottom: 10px;
}

.no-operation {
  color: #909399;
  font-size: 12px;
  font-style: italic;
}
</style>
