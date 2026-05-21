<template>
  <div class="datetime-picker-wrapper">
    <el-date-picker
      v-model="dateTimeValue"
      type="datetime"
      :placeholder="placeholder"
      :style="{ width: '100%', ...customStyle }"
      :format="displayFormat"
      :value-format="valueFormat"
      :clearable="clearable"
      :disabled="disabled"
      :shortcuts="shortcuts"
      :disabled-date="disabledDate"
      :default-time="defaultTime"
      @change="handleChange"
      @blur="handleBlur"
      @focus="handleFocus"
      class="chinese-datetime-picker"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'

interface Props {
  modelValue?: string | null
  placeholder?: string
  clearable?: boolean
  disabled?: boolean
  disablePast?: boolean
  customStyle?: Record<string, any>
  displayFormat?: string
  valueFormat?: string
  shortcuts?: Array<{
    text: string
    value: () => Date
  }>
}

interface Emits {
  (e: 'update:modelValue', value: string | null): void
  (e: 'change', value: string | null): void
  (e: 'blur', event: Event): void
  (e: 'focus', event: Event): void
}

const props = withDefaults(defineProps<Props>(), {
  placeholder: '请选择日期和时间',
  clearable: true,
  disabled: false,
  disablePast: true,
  displayFormat: 'YYYY年MM月DD日 HH:mm:ss',
  valueFormat: 'YYYY-MM-DD HH:mm:ss',
  shortcuts: () => [
    {
      text: '现在',
      value: () => new Date()
    },
    {
      text: '今天结束',
      value: () => {
        const now = new Date()
        now.setHours(23, 59, 59, 999)
        return now
      }
    },
    {
      text: '明天结束',
      value: () => {
        const tomorrow = new Date()
        tomorrow.setDate(tomorrow.getDate() + 1)
        tomorrow.setHours(23, 59, 59, 999)
        return tomorrow
      }
    },
    {
      text: '1周后',
      value: () => {
        const date = new Date()
        date.setDate(date.getDate() + 7)
        date.setHours(23, 59, 59, 999)
        return date
      }
    },
    {
      text: '1个月后',
      value: () => {
        const date = new Date()
        date.setMonth(date.getMonth() + 1)
        date.setHours(23, 59, 59, 999)
        return date
      }
    },
    {
      text: '3个月后',
      value: () => {
        const date = new Date()
        date.setMonth(date.getMonth() + 3)
        date.setHours(23, 59, 59, 999)
        return date
      }
    },
    {
      text: '6个月后',
      value: () => {
        const date = new Date()
        date.setMonth(date.getMonth() + 6)
        date.setHours(23, 59, 59, 999)
        return date
      }
    },
    {
      text: '1年后',
      value: () => {
        const date = new Date()
        date.setFullYear(date.getFullYear() + 1)
        date.setHours(23, 59, 59, 999)
        return date
      }
    }
  ]
})

const emit = defineEmits<Emits>()

// 内部值
const dateTimeValue = ref<string | null>(props.modelValue || null)

// 监听外部值变化
watch(() => props.modelValue, (newValue) => {
  dateTimeValue.value = newValue || null
})

// 禁用过去的日期
const disabledDate = computed(() => {
  if (!props.disablePast) return undefined
  
  return (time: Date) => {
    return time.getTime() < Date.now() - 24 * 60 * 60 * 1000
  }
})

// 默认时间设置
const defaultTime = new Date(2000, 1, 1, 23, 59, 59)

// 处理值变化
const handleChange = (value: string | null) => {
  emit('update:modelValue', value)
  emit('change', value)
}

// 处理失焦事件
const handleBlur = (event: Event) => {
  emit('blur', event)
}

// 处理聚焦事件
const handleFocus = (event: Event) => {
  emit('focus', event)
}
</script>

<style scoped>
.datetime-picker-wrapper {
  width: 100%;
}

.chinese-datetime-picker {
  width: 100%;
}

/* 自定义样式 */
:deep(.el-date-editor) {
  width: 100%;
}

:deep(.el-date-editor .el-input__inner) {
  text-align: left;
}

/* 防止滚轮事件影响时间选择 */
:deep(.el-date-editor) {
  overflow: hidden;
}

:deep(.el-picker-panel__content) {
  overflow: hidden;
}

/* 时间选择器样式优化 */
:deep(.el-time-spinner) {
  width: 100%;
}

:deep(.el-time-spinner__wrapper) {
  max-height: 190px;
}

/* 快捷选项样式 */
:deep(.el-picker-panel__sidebar) {
  width: 110px;
}

:deep(.el-picker-panel__shortcut) {
  display: block;
  width: 100%;
  border: 0;
  background-color: transparent;
  line-height: 28px;
  font-size: 14px;
  color: #606266;
  text-align: left;
  outline: none;
  cursor: pointer;
  margin-bottom: 0;
  padding-left: 12px;
  padding-right: 12px;
}

:deep(.el-picker-panel__shortcut:hover) {
  color: #409eff;
  background-color: #f5f7fa;
}

:deep(.el-picker-panel__shortcut.active) {
  background-color: #e6f7ff;
  color: #409eff;
}
</style>
