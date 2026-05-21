<template>
  <div class="datetime-picker-input">
    <!-- 输入框显示 -->
    <el-input
      :model-value="displayValue"
      :placeholder="placeholder"
      readonly
      @click="showDialog"
      class="datetime-input"
    >
      <template #suffix>
        <el-icon class="datetime-icon">
          <Calendar />
        </el-icon>
      </template>
    </el-input>

    <!-- 弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      title="选择日期和时间"
      width="500px"
      :before-close="handleClose"
    >
      <AdvancedDateTimePicker
        v-model="tempValue"
        :disable-past="disablePast"
        :shortcuts="shortcuts"
        @confirm="handleConfirm"
      />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { Calendar } from '@element-plus/icons-vue'
import AdvancedDateTimePicker from './AdvancedDateTimePicker.vue'

interface Props {
  modelValue?: string | null
  placeholder?: string
  disablePast?: boolean
  shortcuts?: Array<{
    text: string
    value: () => Date
  }>
}

interface Emits {
  (e: 'update:modelValue', value: string | null): void
  (e: 'change', value: string | null): void
}

const props = withDefaults(defineProps<Props>(), {
  placeholder: '请选择日期和时间',
  disablePast: true,
  shortcuts: () => [
    {
      text: '现在',
      value: () => new Date()
    },
    {
      text: '今天结束',
      value: () => {
        const now = new Date()
        now.setHours(23, 59, 59)
        return now
      }
    },
    {
      text: '明天结束',
      value: () => {
        const tomorrow = new Date()
        tomorrow.setDate(tomorrow.getDate() + 1)
        tomorrow.setHours(23, 59, 59)
        return tomorrow
      }
    },
    {
      text: '1周后',
      value: () => {
        const date = new Date()
        date.setDate(date.getDate() + 7)
        date.setHours(23, 59, 59)
        return date
      }
    },
    {
      text: '1个月后',
      value: () => {
        const date = new Date()
        date.setMonth(date.getMonth() + 1)
        date.setHours(23, 59, 59)
        return date
      }
    },
    {
      text: '3个月后',
      value: () => {
        const date = new Date()
        date.setMonth(date.getMonth() + 3)
        date.setHours(23, 59, 59)
        return date
      }
    },
    {
      text: '1年后',
      value: () => {
        const date = new Date()
        date.setFullYear(date.getFullYear() + 1)
        date.setHours(23, 59, 59)
        return date
      }
    }
  ]
})

const emit = defineEmits<Emits>()

// 弹窗状态
const dialogVisible = ref(false)

// 临时值
const tempValue = ref<string | null>(props.modelValue || null)

// 监听外部值变化
watch(() => props.modelValue, (newValue) => {
  tempValue.value = newValue || null
})

// 显示值
const displayValue = computed(() => {
  if (!props.modelValue) return ''
  
  try {
    const date = new Date(props.modelValue)
    return `${date.getFullYear()}年${String(date.getMonth() + 1).padStart(2, '0')}月${String(date.getDate()).padStart(2, '0')}日 ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
  } catch (error) {
    return props.modelValue
  }
})

// 显示弹窗
const showDialog = () => {
  tempValue.value = props.modelValue || null
  dialogVisible.value = true
}

// 确认选择
const handleConfirm = (value: string | null) => {
  emit('update:modelValue', value)
  emit('change', value)
  dialogVisible.value = false
}

// 关闭弹窗
const handleClose = () => {
  // 恢复原值
  tempValue.value = props.modelValue || null
  dialogVisible.value = false
}
</script>

<style scoped>
.datetime-picker-input {
  width: 100%;
}

.datetime-input {
  cursor: pointer;
}

:deep(.el-input__inner) {
  cursor: pointer;
}

.datetime-icon {
  color: #c0c4cc;
  cursor: pointer;
}

.datetime-icon:hover {
  color: #409eff;
}
</style>
