"""
通用数据模型
"""
from typing import Generic, TypeVar, List, Optional
from pydantic import BaseModel, Field

# 泛型类型变量
T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    items: List[T] = Field(..., description="数据列表")
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    pages: int = Field(..., description="总页数")
    
    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    """消息响应模型"""
    message: str = Field(..., description="响应消息")
    code: int = Field(default=200, description="状态码")
    
    class Config:
        from_attributes = True

class IDResponse(BaseModel):
    """ID响应模型"""
    id: int = Field(..., description="资源ID")
    message: str = Field(default="操作成功", description="响应消息")
    
    class Config:
        from_attributes = True

class StatusResponse(BaseModel):
    """状态响应模型"""
    success: bool = Field(..., description="操作是否成功")
    message: str = Field(..., description="响应消息")
    data: Optional[dict] = Field(default=None, description="额外数据")
    
    class Config:
        from_attributes = True

class BaseFilter(BaseModel):
    """基础过滤器模型"""
    search: Optional[str] = Field(default=None, description="搜索关键词")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")
    
    class Config:
        from_attributes = True

class DateRangeFilter(BaseFilter):
    """日期范围过滤器"""
    start_date: Optional[str] = Field(default=None, description="开始日期")
    end_date: Optional[str] = Field(default=None, description="结束日期")
    
    class Config:
        from_attributes = True
