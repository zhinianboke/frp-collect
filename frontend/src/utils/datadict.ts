/**
 * 数据字典工具函数
 */
import { getDataDictOptions } from '@/api/datadict'

// 数据字典缓存
const dictCache = new Map<string, any>()

/**
 * 获取数据字典选项
 * @param dictCode 字典代码
 * @returns 字典选项数组
 */
export const getDictOptions = async (dictCode: string) => {
  try {
    // 检查缓存
    if (dictCache.has(dictCode)) {
      return dictCache.get(dictCode)
    }

    // 从API获取
    const response = await getDataDictOptions(dictCode)
    const options = response.items || []
    
    // 缓存结果
    dictCache.set(dictCode, options)
    
    return options
  } catch (error) {
    console.error(`获取数据字典 ${dictCode} 失败:`, error)
    return []
  }
}

/**
 * 根据字典代码和项目代码获取显示值
 * @param dictCode 字典代码
 * @param itemCode 项目代码
 * @returns 显示值
 */
export const getDictLabel = async (dictCode: string, itemCode: string): Promise<string> => {
  try {
    const options = await getDictOptions(dictCode)
    const item = options.find((opt: any) => opt.item_code === itemCode)
    return item?.item_value || itemCode
  } catch (error) {
    console.error(`获取字典标签失败:`, error)
    return itemCode
  }
}

/**
 * 创建字典映射对象
 * @param dictCode 字典代码
 * @returns 映射对象 { code: label }
 */
export const createDictMap = async (dictCode: string): Promise<Record<string, string>> => {
  try {
    const options = await getDictOptions(dictCode)
    const map: Record<string, string> = {}
    
    options.forEach((item: any) => {
      map[item.item_code] = item.item_value
    })
    
    return map
  } catch (error) {
    console.error(`创建字典映射失败:`, error)
    return {}
  }
}

/**
 * FRP配置状态相关工具函数
 */
export const frpConfigStatus = {
  /**
   * 获取状态显示文本
   */
  getStatusText: async (status: string): Promise<string> => {
    return await getDictLabel('frp_config_status', status)
  },

  /**
   * 获取状态标签类型
   */
  getStatusTagType: (status: string): string => {
    const typeMap: Record<string, string> = {
      active: 'success',
      inactive: 'warning', 
      expired: 'danger',
      disabled: 'info',
      suspended: 'warning'
    }
    return typeMap[status] || 'info'
  },

  /**
   * 获取所有状态选项
   */
  getStatusOptions: async () => {
    return await getDictOptions('frp_config_status')
  },

  /**
   * 创建状态映射
   */
  createStatusMap: async (): Promise<Record<string, string>> => {
    return await createDictMap('frp_config_status')
  }
}

/**
 * 清除字典缓存
 * @param dictCode 字典代码，不传则清除所有缓存
 */
export const clearDictCache = (dictCode?: string) => {
  if (dictCode) {
    dictCache.delete(dictCode)
  } else {
    dictCache.clear()
  }
}

/**
 * 定时任务相关工具函数
 */
export const scheduledTask = {
  /**
   * 获取任务类型显示文本
   */
  getTaskTypeText: async (taskType: string): Promise<string> => {
    return await getDictLabel('scheduled_task_type', taskType)
  },

  /**
   * 获取任务类型标签类型
   */
  getTaskTypeTagType: (taskType: string): string => {
    const typeMap: Record<string, string> = {
      DELETE_EXPIRED_CHANNELS: 'danger',
      UPDATE_EXPIRED_PACKAGES: 'warning',
      CLEANUP_TEMP_FILES: 'info',
      BACKUP_DATABASE: 'success'
    }
    return typeMap[taskType] || 'info'
  },

  /**
   * 获取任务状态显示文本
   */
  getTaskStatusText: async (status: string): Promise<string> => {
    return await getDictLabel('scheduled_task_status', status)
  },

  /**
   * 获取任务状态标签类型
   */
  getTaskStatusTagType: (status: string): string => {
    const typeMap: Record<string, string> = {
      ENABLED: 'success',
      DISABLED: 'info',
      RUNNING: 'warning',
      ERROR: 'danger'
    }
    return typeMap[status] || 'info'
  },

  /**
   * 获取所有任务类型选项
   */
  getTaskTypeOptions: async () => {
    return await getDictOptions('scheduled_task_type')
  },

  /**
   * 获取所有任务状态选项
   */
  getTaskStatusOptions: async () => {
    return await getDictOptions('scheduled_task_status')
  },

  /**
   * 创建任务类型映射
   */
  createTaskTypeMap: async (): Promise<Record<string, string>> => {
    return await createDictMap('scheduled_task_type')
  },

  /**
   * 创建任务状态映射
   */
  createTaskStatusMap: async (): Promise<Record<string, string>> => {
    return await createDictMap('scheduled_task_status')
  }
}

/**
 * 预加载常用字典
 */
export const preloadCommonDicts = async () => {
  const commonDicts = [
    'frp_config_status',
    'scheduled_task_type',
    'scheduled_task_status'
  ]

  for (const dictCode of commonDicts) {
    try {
      await getDictOptions(dictCode)
      console.log(`✅ 预加载字典 ${dictCode} 成功`)
    } catch (error) {
      console.error(`❌ 预加载字典 ${dictCode} 失败:`, error)
    }
  }
}
