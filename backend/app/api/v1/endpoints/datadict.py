"""
数据字典管理API端点
"""
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import DataDict, DataDictList, User
from app.schemas.datadict import (
    DataDictCreate, DataDictUpdate, DataDictResponse, DataDictListResponse,
    DataDictListItemCreate, DataDictListItemUpdate, DataDictListItemResponse, DataDictListItemListResponse
)
from app.utils.dependencies import get_admin_user

router = APIRouter()


@router.get("", response_model=DataDictListResponse)
@router.get("/", response_model=DataDictListResponse)
def get_data_dicts(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    dict_code: str = Query(None, description="字典代码"),
    dict_name: str = Query(None, description="字典名称"),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取数据字典列表"""
    
    # 计算分页参数
    skip = (page - 1) * page_size
    
    # 构建查询
    query = db.query(DataDict)
    
    if dict_code:
        query = query.filter(DataDict.dict_code.contains(dict_code))
    
    if dict_name:
        query = query.filter(DataDict.dict_name.contains(dict_name))
    
    # 获取总数
    total = query.count()
    
    # 获取分页数据
    data_dicts = query.offset(skip).limit(page_size).all()
    
    return DataDictListResponse(
        items=[DataDictResponse.model_validate(dd) for dd in data_dicts],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("/", response_model=DataDictResponse)
def create_data_dict(
    dict_data: DataDictCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建数据字典"""
    
    # 检查字典代码是否已存在
    existing_dict = db.query(DataDict).filter(DataDict.dict_code == dict_data.dict_code).first()
    if existing_dict:
        return {
            "success": False,
            "message": "字典代码已存在"
        }
    
    # 创建数据字典
    data_dict = DataDict(
        dict_code=dict_data.dict_code,
        dict_name=dict_data.dict_name,
        create_user=current_user.username
    )
    
    db.add(data_dict)
    db.commit()
    db.refresh(data_dict)
    
    return DataDictResponse.model_validate(data_dict)


# 公共API - 不需要认证（必须放在 /{dict_code} 之前，避免路由冲突）
@router.get("/{dict_code}/options")
def get_data_dict_options(
    dict_code: str,
    db: Session = Depends(get_db)
) -> Any:
    """获取数据字典选项（公共接口，用于下拉框等）"""

    # 检查字典是否存在
    data_dict = db.query(DataDict).filter(DataDict.dict_code == dict_code).first()
    if not data_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"数据字典不存在: {dict_code}"
        )

    # 获取所有明细数据，按order_no排序
    items = db.query(DataDictList).filter(
        DataDictList.dict_code == dict_code
    ).order_by(DataDictList.order_no).all()

    return {
        "dict_code": dict_code,
        "dict_name": data_dict.dict_name,
        "items": [
            {
                "item_code": item.item_code,
                "item_value": item.item_value,
                "order_no": item.order_no
            }
            for item in items
        ]
    }


@router.get("/{dict_code}", response_model=DataDictResponse)
def get_data_dict(
    dict_code: str,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取数据字典详情"""
    
    data_dict = db.query(DataDict).filter(DataDict.dict_code == dict_code).first()
    if not data_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="数据字典不存在"
        )
    
    return DataDictResponse.model_validate(data_dict)


# 禁用数据字典的编辑和删除功能
# @router.put("/{dict_code}", response_model=DataDictResponse)
# def update_data_dict(
#     dict_code: str,
#     dict_data: DataDictUpdate,
#     current_user: User = Depends(get_admin_user),
#     db: Session = Depends(get_db)
# ) -> Any:
#     """更新数据字典 - 已禁用"""
#     raise HTTPException(
#         status_code=status.HTTP_403_FORBIDDEN,
#         detail="数据字典不允许编辑"
#     )


# @router.delete("/{dict_code}")
# def delete_data_dict(
#     dict_code: str,
#     current_user: User = Depends(get_admin_user),
#     db: Session = Depends(get_db)
# ) -> Any:
#     """删除数据字典 - 已禁用"""
#     raise HTTPException(
#         status_code=status.HTTP_403_FORBIDDEN,
#         detail="数据字典不允许删除"
#     )


# 数据字典明细相关API
@router.get("/{dict_code}/items", response_model=DataDictListItemListResponse)
def get_data_dict_items(
    dict_code: str,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取数据字典明细列表"""
    
    # 检查字典是否存在
    data_dict = db.query(DataDict).filter(DataDict.dict_code == dict_code).first()
    if not data_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="数据字典不存在"
        )
    
    # 计算分页参数
    skip = (page - 1) * page_size
    
    # 获取明细数据
    query = db.query(DataDictList).filter(DataDictList.dict_code == dict_code).order_by(DataDictList.order_no)
    total = query.count()
    items = query.offset(skip).limit(page_size).all()
    
    return DataDictListItemListResponse(
        items=[DataDictListItemResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("/{dict_code}/items", response_model=DataDictListItemResponse)
def create_data_dict_item(
    dict_code: str,
    item_data: DataDictListItemCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建数据字典明细"""
    
    # 检查字典是否存在
    data_dict = db.query(DataDict).filter(DataDict.dict_code == dict_code).first()
    if not data_dict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="数据字典不存在"
        )
    
    # 检查明细代码是否已存在
    existing_item = db.query(DataDictList).filter(
        DataDictList.dict_code == dict_code,
        DataDictList.item_code == item_data.item_code
    ).first()
    if existing_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="字典明细代码已存在"
        )
    
    # 创建明细
    dict_item = DataDictList(
        dict_code=dict_code,
        item_code=item_data.item_code,
        item_value=item_data.item_value,
        order_no=item_data.order_no or 0,
        create_user=current_user.username
    )
    
    db.add(dict_item)
    db.commit()
    db.refresh(dict_item)
    
    return DataDictListItemResponse.model_validate(dict_item)


# 禁用数据字典明细的编辑功能
# @router.put("/{dict_code}/items/{item_code}", response_model=DataDictListItemResponse)
# def update_data_dict_item(
#     dict_code: str,
#     item_code: str,
#     item_data: DataDictListItemUpdate,
#     current_user: User = Depends(get_admin_user),
#     db: Session = Depends(get_db)
# ) -> Any:
#     """更新数据字典明细 - 已禁用"""
#     raise HTTPException(
#         status_code=status.HTTP_403_FORBIDDEN,
#         detail="数据字典明细不允许编辑"
#     )


# 禁用数据字典明细的删除功能
# @router.delete("/{dict_code}/items/{item_code}")
# def delete_data_dict_item(
#     dict_code: str,
#     item_code: str,
#     current_user: User = Depends(get_admin_user),
#     db: Session = Depends(get_db)
# ) -> Any:
#     """删除数据字典明细 - 已禁用"""
#     raise HTTPException(
#         status_code=status.HTTP_403_FORBIDDEN,
#         detail="数据字典明细不允许删除"
#     )
