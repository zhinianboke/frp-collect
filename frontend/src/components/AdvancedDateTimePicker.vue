<template>
  <div class="advanced-datetime-picker">
    <div class="picker-container">
      <!-- 日期选择 -->
      <div class="date-section">
        <label class="section-label">选择日期</label>
        <el-date-picker
          v-model="dateValue"
          type="date"
          placeholder="选择日期"
          format="YYYY年MM月DD日"
          value-format="YYYY-MM-DD"
          :disabled-date="disabledDate"
          :clearable="false"
          style="width: 100%"
          @change="handleDateChange"
        />
      </div>

      <!-- 时间选择 -->
      <div class="time-section">
        <label class="section-label">选择时间</label>
        <div class="time-inputs">
          <div class="time-input-group">
            <label>时</label>
            <el-select
              v-model="timeValue.hour"
              placeholder="时"
              @change="handleTimeChange"
            >
              <el-option
                v-for="hour in 24"
                :key="hour - 1"
                :label="String(hour - 1).padStart(2, '0')"
                :value="hour - 1"
              />
            </el-select>
          </div>
          
          <div class="time-input-group">
            <label>分</label>
            <el-select
              v-model="timeValue.minute"
              placeholder="分"
              @change="handleTimeChange"
            >
              <el-option
                v-for="minute in 60"
                :key="minute - 1"
                :label="String(minute - 1).padStart(2, '0')"
                :value="minute - 1"
              />
            </el-select>
          </div>
          
          <div class="time-input-group">
            <label>秒</label>
            <el-select
              v-model="timeValue.second"
              placeholder="秒"
              @change="handleTimeChange"
            >
              <el-option
                v-for="second in 60"
                :key="second - 1"
                :label="String(second - 1).padStart(2, '0')"
                :value="second - 1"
              />
            </el-select>
          </div>
        </div>
      </div>

      <!-- 快捷选择 -->
      <div class="shortcuts-section">
        <label class="section-label">快捷选择</label>
        <div class="shortcuts-grid">
          <el-button
            v-for="shortcut in shortcuts"
            :key="shortcut.text"
            size="small"
            @click="handleShortcut(shortcut)"
          >
            {{ shortcut.text }}
          </el-button>
        </div>
      </div>

      <!-- 预览 -->
      <div class="preview-section">
        <label class="section-label">选择结果</label>
        <div class="preview-value">
          {{ previewText }}
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="actions">
        <el-button @click="handleClear">清空</el-button>
        <el-button type="primary" @click="handleConfirm">确认</el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, reactive } from 'vue'

interface Props {
  modelValue?: string | null
  disablePast?: boolean
  shortcuts?: Array<{
    text: string
    value: () => Date
  }>
}

interface Emits {
  (e: 'update:modelValue', value: string | null): void
  (e: 'change', value: string | null): void
  (e: 'confirm', value: string | null): void
}

const props = withDefaults(defineProps<Props>(), {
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

// 日期值
const dateValue = ref<string>('')

// 时间值
const timeValue = reactive({
  hour: 23,
  minute: 59,
  second: 59
})

// 初始化值
const initializeValue = () => {
  if (props.modelValue) {
    const date = new Date(props.modelValue)
    dateValue.value = date.toISOString().split('T')[0]
    timeValue.hour = date.getHours()
    timeValue.minute = date.getMinutes()
    timeValue.second = date.getSeconds()
  } else {
    // 默认设置为明天结束时间
    const tomorrow = new Date()
    tomorrow.setDate(tomorrow.getDate() + 1)
    tomorrow.setHours(23, 59, 59)
    
    dateValue.value = tomorrow.toISOString().split('T')[0]
    timeValue.hour = 23
    timeValue.minute = 59
    timeValue.second = 59
  }
}

// 监听外部值变化
watch(() => props.modelValue, () => {
  initializeValue()
}, { immediate: true })

// 禁用过去的日期
const disabledDate = computed(() => {
  if (!props.disablePast) return undefined
  
  return (time: Date) => {
    return time.getTime() < Date.now() - 24 * 60 * 60 * 1000
  }
})

// 预览文本
const previewText = computed(() => {
  if (!dateValue.value) return '请选择日期和时间'
  
  const date = new Date(dateValue.value)
  date.setHours(timeValue.hour, timeValue.minute, timeValue.second)
  
  return `${date.getFullYear()}年${String(date.getMonth() + 1).padStart(2, '0')}月${String(date.getDate()).padStart(2, '0')}日 ${String(timeValue.hour).padStart(2, '0')}:${String(timeValue.minute).padStart(2, '0')}:${String(timeValue.second).padStart(2, '0')}`
})

// 获取完整的日期时间值
const getFullDateTime = (): string | null => {
  if (!dateValue.value) return null
  
  const date = new Date(dateValue.value)
  date.setHours(timeValue.hour, timeValue.minute, timeValue.second)
  
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(timeValue.hour).padStart(2, '0')}:${String(timeValue.minute).padStart(2, '0')}:${String(timeValue.second).padStart(2, '0')}`
}

// 处理日期变化
const handleDateChange = () => {
  const fullDateTime = getFullDateTime()
  emit('update:modelValue', fullDateTime)
  emit('change', fullDateTime)
}

// 处理时间变化
const handleTimeChange = () => {
  const fullDateTime = getFullDateTime()
  emit('update:modelValue', fullDateTime)
  emit('change', fullDateTime)
}

// 处理快捷选择
const handleShortcut = (shortcut: { text: string; value: () => Date }) => {
  const date = shortcut.value()
  dateValue.value = date.toISOString().split('T')[0]
  timeValue.hour = date.getHours()
  timeValue.minute = date.getMinutes()
  timeValue.second = date.getSeconds()
  
  const fullDateTime = getFullDateTime()
  emit('update:modelValue', fullDateTime)
  emit('change', fullDateTime)
}

// 清空
const handleClear = () => {
  dateValue.value = ''
  timeValue.hour = 23
  timeValue.minute = 59
  timeValue.second = 59
  emit('update:modelValue', null)
  emit('change', null)
}

// 确认
const handleConfirm = () => {
  const fullDateTime = getFullDateTime()
  emit('confirm', fullDateTime)
}
</script>

<style scoped>
.advanced-datetime-picker {
  width: 100%;
}

.picker-container {
  padding: 16px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: #fff;
}

.section-label {
  display: block;
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
  font-weight: 500;
}

.date-section,
.time-section,
.shortcuts-section,
.preview-section {
  margin-bottom: 16px;
}

.time-inputs {
  display: flex;
  gap: 12px;
}

.time-input-group {
  flex: 1;
}

.time-input-group label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
  text-align: center;
}

.shortcuts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(80px, 1fr));
  gap: 8px;
}

.preview-section {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.preview-value {
  font-size: 16px;
  color: #303133;
  font-weight: 500;
  text-align: center;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}
</style>
