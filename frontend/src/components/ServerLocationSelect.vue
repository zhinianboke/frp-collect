<template>
  <el-select
    v-model="selectedValue"
    :placeholder="placeholder"
    :disabled="disabled"
    :clearable="clearable"
    :filterable="filterable"
    @change="handleChange"
    style="width: 100%"
  >
    <el-option
      v-for="option in locationOptions"
      :key="option.item_code"
      :label="option.item_value"
      :value="option.item_code"
    />
  </el-select>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, readonly } from 'vue'
import { getDictOptions } from '@/api/datadict'
import { ElMessage } from 'element-plus'

interface LocationOption {
  item_code: string
  item_value: string
  order_no: number
}

interface Props {
  modelValue?: string
  placeholder?: string
  disabled?: boolean
  clearable?: boolean
  filterable?: boolean
}

interface Emits {
  (e: 'update:modelValue', value: string): void
  (e: 'change', value: string): void
}

const props = withDefaults(defineProps<Props>(), {
  placeholder: '请选择服务器位置',
  disabled: false,
  clearable: true,
  filterable: true
})

const emit = defineEmits<Emits>()

// 响应式数据
const selectedValue = ref<string>(props.modelValue || '')
const locationOptions = ref<LocationOption[]>([])
const loading = ref(false)

// 监听外部值变化
watch(() => props.modelValue, (newValue) => {
  selectedValue.value = newValue || ''
})

// 处理选择变化
const handleChange = (value: string) => {
  emit('update:modelValue', value)
  emit('change', value)
}

// 加载服务器位置选项
const loadLocationOptions = async () => {
  try {
    loading.value = true
    const response = await getDictOptions('server_location')
    
    if (response && response.items) {
      // 按order_no排序
      locationOptions.value = response.items.sort((a: LocationOption, b: LocationOption) => a.order_no - b.order_no)
    } else {
      locationOptions.value = []
    }
  } catch (error) {
    console.error('加载服务器位置选项失败:', error)
    ElMessage.error('加载服务器位置选项失败')
    locationOptions.value = []
  } finally {
    loading.value = false
  }
}

// 组件挂载时加载选项
onMounted(() => {
  loadLocationOptions()
})

// 暴露方法给父组件
defineExpose({
  loadLocationOptions,
  locationOptions: readonly(locationOptions)
})
</script>

<style scoped>
/* 组件样式 */
</style>
