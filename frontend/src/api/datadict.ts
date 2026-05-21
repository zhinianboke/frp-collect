/**
 * 数据字典管理API
 */
import request from './request'

// 获取数据字典列表
export const getDataDicts = (params?: any) => {
  return request({
    url: '/datadict',
    method: 'get',
    params
  })
}

// 创建数据字典
export const createDataDict = (data: any) => {
  return request({
    url: '/datadict',
    method: 'post',
    data
  })
}

// 获取数据字典详情
export const getDataDict = (dictCode: string) => {
  return request({
    url: `/datadict/${dictCode}`,
    method: 'get'
  })
}

// 更新数据字典
export const updateDataDict = (dictCode: string, data: any) => {
  return request({
    url: `/datadict/${dictCode}`,
    method: 'put',
    data
  })
}

// 删除数据字典
export const deleteDataDict = (dictCode: string) => {
  return request({
    url: `/datadict/${dictCode}`,
    method: 'delete'
  })
}

// 获取数据字典明细列表
export const getDataDictItems = (dictCode: string, params?: any) => {
  return request({
    url: `/datadict/${dictCode}/items`,
    method: 'get',
    params
  })
}

// 创建数据字典明细
export const createDataDictItem = (dictCode: string, data: any) => {
  return request({
    url: `/datadict/${dictCode}/items`,
    method: 'post',
    data
  })
}

// 更新数据字典明细
export const updateDataDictItem = (dictCode: string, itemCode: string, data: any) => {
  return request({
    url: `/datadict/${dictCode}/items/${itemCode}`,
    method: 'put',
    data
  })
}

// 删除数据字典明细
export const deleteDataDictItem = (dictCode: string, itemCode: string) => {
  return request({
    url: `/datadict/${dictCode}/items/${itemCode}`,
    method: 'delete'
  })
}

// 获取数据字典选项（公共接口）
export const getDataDictOptions = (dictCode: string) => {
  return request({
    url: `/datadict/${dictCode}/options`,
    method: 'get'
  })
}

// 获取指定数据字典的所有选项（用于下拉框等）
export const getDictOptions = (dictCode: string) => {
  return request({
    url: `/datadict/${dictCode}/options`,
    method: 'get'
  })
}
