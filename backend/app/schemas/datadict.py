"""
数据字典相关的Pydantic模式
"""
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime


class DataDictCreate(BaseModel):
    """创建数据字典"""
    dict_code: str
    dict_name: str


class DataDictUpdate(BaseModel):
    """更新数据字典"""
    dict_name: Optional[str] = None


class DataDictListItemCreate(BaseModel):
    """创建数据字典明细"""
    item_code: str
    item_value: str
    order_no: Optional[int] = 0


class DataDictListItemUpdate(BaseModel):
    """更新数据字典明细"""
    item_value: Optional[str] = None
    order_no: Optional[int] = None


class DataDictListItemResponse(BaseModel):
    """数据字典明细响应"""
    dict_code: str
    item_code: str
    item_value: str
    order_no: int
    create_user: str
    create_time: datetime
    update_time: datetime
    
    class Config:
        from_attributes = True


class DataDictResponse(BaseModel):
    """数据字典响应"""
    dict_code: str
    dict_name: str
    create_user: str
    create_time: datetime
    update_time: datetime
    items: Optional[List[DataDictListItemResponse]] = []
    
    class Config:
        from_attributes = True


class DataDictListResponse(BaseModel):
    """数据字典列表响应"""
    items: List[DataDictResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class DataDictListItemListResponse(BaseModel):
    """数据字典明细列表响应"""
    items: List[DataDictListItemResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
