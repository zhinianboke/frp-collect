"""
数据字典模型
"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import Base


class DataDict(Base):
    """数据字典表"""
    __tablename__ = "sys_datadict"

    dict_code = Column(String(50), primary_key=True, comment='字典代码')
    dict_name = Column(String(100), nullable=False, comment='字典名称')
    create_user = Column(String(50), nullable=False, comment='创建人')
    create_time = Column(DateTime, default=datetime.utcnow, comment='创建时间')
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    # 关联关系
    items = relationship("DataDictList", back_populates="dict", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<DataDict(dict_code='{self.dict_code}', dict_name='{self.dict_name}')>"


class DataDictList(Base):
    """数据字典明细表"""
    __tablename__ = "sys_datadict_list"

    dict_code = Column(String(50), ForeignKey('sys_datadict.dict_code'), primary_key=True, comment='字典代码')
    item_code = Column(String(50), primary_key=True, comment='字典code')
    item_value = Column(String(200), nullable=False, comment='字典值')
    order_no = Column(Integer, default=0, comment='顺序')
    create_user = Column(String(50), nullable=False, comment='创建人')
    create_time = Column(DateTime, default=datetime.utcnow, comment='创建时间')
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    # 关联关系
    dict = relationship("DataDict", back_populates="items")
    
    def __repr__(self):
        return f"<DataDictList(dict_code='{self.dict_code}', item_code='{self.item_code}', item_value='{self.item_value}')>"
