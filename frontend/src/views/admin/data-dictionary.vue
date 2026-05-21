<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">数据字典管理</h1>
      <p class="page-description">管理系统中的数据字典，包括支付渠道、状态等配置</p>
    </div>

    <!-- 字典类型选择 -->
    <div class="dictionary-types">
      <el-card>
        <template #header>
          <div class="card-header">
            <h3>字典类型</h3>
            <el-button type="primary" @click="openAddTypeDialog">
              <el-icon><Plus /></el-icon>
              添加类型
            </el-button>
          </div>
        </template>

        <el-table :data="dictionaryTypes" style="width: 100%">
          <el-table-column prop="type_code" label="类型编码" width="200" />
          <el-table-column prop="type_name" label="类型名称" width="200" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
                {{ scope.row.status === 'active' ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200">
            <template #default="scope">
              <el-button size="small" @click="viewDictionaryItems(scope.row)">
                查看项目
              </el-button>
              <el-button size="small" type="primary" @click="editDictionaryType(scope.row)">
                编辑
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>

    <!-- 字典项目 -->
    <div v-if="selectedType" class="dictionary-items">
      <el-card>
        <template #header>
          <div class="card-header">
            <h3>{{ selectedType.type_name }} - 字典项目</h3>
            <el-button type="primary" @click="openAddItemDialog">
              <el-icon><Plus /></el-icon>
              添加项目
            </el-button>
          </div>
        </template>

        <el-table :data="dictionaryItems" style="width: 100%">
          <el-table-column prop="item_code" label="项目编码" width="150" />
          <el-table-column prop="item_name" label="项目名称" width="150" />
          <el-table-column prop="item_value" label="项目值" width="150" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="sort_order" label="排序" width="80" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
                {{ scope.row.status === 'active' ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150">
            <template #default="scope">
              <el-button size="small" type="primary" @click="editDictionaryItem(scope.row)">
                编辑
              </el-button>
              <el-button size="small" type="danger" @click="deleteDictionaryItem(scope.row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>

    <!-- 添加/编辑字典类型对话框 -->
    <el-dialog
      v-model="typeDialogVisible"
      :title="editingType ? '编辑字典类型' : '添加字典类型'"
      width="500px"
    >
      <el-form :model="typeForm" label-width="100px">
        <el-form-item label="类型编码" required>
          <el-input v-model="typeForm.type_code" placeholder="请输入类型编码" />
        </el-form-item>
        <el-form-item label="类型名称" required>
          <el-input v-model="typeForm.type_name" placeholder="请输入类型名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="typeForm.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="typeForm.status" style="width: 100%">
            <el-option label="启用" value="active" />
            <el-option label="禁用" value="inactive" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="typeDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveDictionaryType">
          {{ saving ? '保存中...' : '保存' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 添加/编辑字典项目对话框 -->
    <el-dialog
      v-model="itemDialogVisible"
      :title="editingItem ? '编辑字典项目' : '添加字典项目'"
      width="500px"
    >
      <el-form :model="itemForm" label-width="100px">
        <el-form-item label="项目编码" required>
          <el-input v-model="itemForm.item_code" placeholder="请输入项目编码" />
        </el-form-item>
        <el-form-item label="项目名称" required>
          <el-input v-model="itemForm.item_name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目值" required>
          <el-input v-model="itemForm.item_value" placeholder="请输入项目值" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="itemForm.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="itemForm.sort_order" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="itemForm.status" style="width: 100%">
            <el-option label="启用" value="active" />
            <el-option label="禁用" value="inactive" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="itemDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveDictionaryItem">
          {{ saving ? '保存中...' : '保存' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

// 响应式数据
const loading = ref(false)
const saving = ref(false)
const typeDialogVisible = ref(false)
const itemDialogVisible = ref(false)
const editingType = ref(false)
const editingItem = ref(false)

const dictionaryTypes = ref([])
const dictionaryItems = ref([])
const selectedType = ref(null)

// 表单数据
const typeForm = reactive({
  type_code: '',
  type_name: '',
  description: '',
  status: 'active'
})

const itemForm = reactive({
  item_code: '',
  item_name: '',
  item_value: '',
  description: '',
  sort_order: 0,
  status: 'active'
})

// 方法
const loadDictionaryTypes = async () => {
  // TODO: 实现API调用
  // 暂时使用模拟数据
  dictionaryTypes.value = [
    {
      id: 1,
      type_code: 'payment_channel',
      type_name: '支付渠道',
      description: '支付渠道类型配置',
      status: 'active'
    },
    {
      id: 2,
      type_code: 'order_status',
      type_name: '订单状态',
      description: '订单状态配置',
      status: 'active'
    }
  ]
}

const viewDictionaryItems = async (type: any) => {
  selectedType.value = type
  // TODO: 实现API调用
  // 暂时使用模拟数据
  if (type.type_code === 'payment_channel') {
    dictionaryItems.value = [
      { id: 1, item_code: 'alipay', item_name: '支付宝', item_value: 'alipay', description: '支付宝支付', sort_order: 1, status: 'active' },
      { id: 2, item_code: 'wechat', item_name: '微信支付', item_value: 'wechat', description: '微信支付', sort_order: 2, status: 'active' },
      { id: 3, item_code: 'qq', item_name: 'QQ钱包', item_value: 'qq', description: 'QQ钱包支付', sort_order: 3, status: 'active' }
    ]
  } else {
    dictionaryItems.value = []
  }
}

const openAddTypeDialog = () => {
  editingType.value = false
  Object.assign(typeForm, {
    type_code: '',
    type_name: '',
    description: '',
    status: 'active'
  })
  typeDialogVisible.value = true
}

const openAddItemDialog = () => {
  editingItem.value = false
  Object.assign(itemForm, {
    item_code: '',
    item_name: '',
    item_value: '',
    description: '',
    sort_order: 0,
    status: 'active'
  })
  itemDialogVisible.value = true
}

const editDictionaryType = (type: any) => {
  editingType.value = true
  Object.assign(typeForm, type)
  typeDialogVisible.value = true
}

const editDictionaryItem = (item: any) => {
  editingItem.value = true
  Object.assign(itemForm, item)
  itemDialogVisible.value = true
}

const saveDictionaryType = async () => {
  // TODO: 实现API调用
  ElMessage.success(editingType.value ? '字典类型更新成功' : '字典类型创建成功')
  typeDialogVisible.value = false
  loadDictionaryTypes()
}

const saveDictionaryItem = async () => {
  // TODO: 实现API调用
  ElMessage.success(editingItem.value ? '字典项目更新成功' : '字典项目创建成功')
  itemDialogVisible.value = false
  viewDictionaryItems(selectedType.value)
}

const deleteDictionaryItem = async (item: any) => {
  try {
    await ElMessageBox.confirm('确定要删除这个字典项目吗？', '确认删除', {
      type: 'warning'
    })
    // TODO: 实现API调用
    ElMessage.success('字典项目删除成功')
    viewDictionaryItems(selectedType.value)
  } catch {
    // 用户取消删除
  }
}

// 初始化
onMounted(() => {
  loadDictionaryTypes()
})
</script>

<style scoped>
.dictionary-types {
  margin-bottom: 20px;
}

.dictionary-items {
  margin-top: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
}
</style>
