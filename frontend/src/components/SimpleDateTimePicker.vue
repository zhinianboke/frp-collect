<template>
  <div class="simple-datetime-picker">
    <el-date-picker
      v-model="dateValue"
      type="date"
      :placeholder="placeholder"
      style="width: 100%"
      format="YYYY年MM月DD日"
      value-format="YYYY-MM-DD"
      :clearable="clearable"
      :disabled="disabled"
      :shortcuts="shortcuts"
      :disabled-date="disabledDate"
      @change="handleChange"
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
}

interface Emits {
  (e: 'update:modelValue', value: string | null): void
  (e: 'change', value: string | null): void
}

const props = withDefaults(defineProps<Props>(), {
  placeholder: '请选择日期和时间',
  clearable: true,
  disabled: false,
  disablePast: true
})

const emit = defineEmits<Emits>()

// 内部日期值（只存储日期部分）
const dateValue = ref<string | null>(null)

// 初始化日期值
const initializeDateValue = () => {
  if (props.modelValue) {
    // 从完整的日期时间字符串中提取日期部分
    const date = props.modelValue.split(' ')[0]
    dateValue.value = date
  } else {
    dateValue.value = null
  }
}

// 监听外部值变化
watch(() => props.modelValue, () => {
  initializeDateValue()
}, { immediate: true })

// 快捷选项（只返回日期）
const shortcuts = [
  {
    text: '今天',
    value: () => new Date()
  },
  {
    text: '明天',
    value: () => {
      const tomorrow = new Date()
      tomorrow.setDate(tomorrow.getDate() + 1)
      return tomorrow
    }
  },
  {
    text: '1周后',
    value: () => {
      const date = new Date()
      date.setDate(date.getDate() + 7)
      return date
    }
  },
  {
    text: '1个月后',
    value: () => {
      const date = new Date()
      date.setMonth(date.getMonth() + 1)
      return date
    }
  },
  {
    text: '3个月后',
    value: () => {
      const date = new Date()
      date.setMonth(date.getMonth() + 3)
      return date
    }
  },
  {
    text: '6个月后',
    value: () => {
      const date = new Date()
      date.setMonth(date.getMonth() + 6)
      return date
    }
  },
  {
    text: '1年后',
    value: () => {
      const date = new Date()
      date.setFullYear(date.getFullYear() + 1)
      return date
    }
  }
]

// 禁用过去的日期
const disabledDate = computed(() => {
  if (!props.disablePast) return undefined

  return (time: Date) => {
    return time.getTime() < Date.now() - 24 * 60 * 60 * 1000
  }
})

// 处理值变化
const handleChange = (value: string | null) => {
  let fullDateTime: string | null = null

  if (value) {
    // 将日期与默认时间 00:00:00 拼接
    fullDateTime = `${value} 00:00:00`
  }

  emit('update:modelValue', fullDateTime)
  emit('change', fullDateTime)
}
</script>

<style scoped>
.simple-datetime-picker {
  width: 100%;
}
</style>
