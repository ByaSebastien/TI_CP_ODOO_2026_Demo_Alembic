from sqlalchemy import Column, Integer, ForeignKey, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.base import Base

class Stock(Base):

    __tablename__ = 'stock'

    id = Column(Integer, primary_key = True)

    product_id = Column(Integer, ForeignKey('product.id'), nullable = False, unique = True)

    quantity = Column(Integer, nullable = False, default = 0, server_default = "0")

    last_updated = Column(DateTime, default = datetime.now, onupdate = datetime.now)

    # critical_level = Column(Integer, nullable = False, default = 0, server_default = "0")
    critical = Column(Integer, nullable = False, default = 0, server_default = "0")

    # reorder_point = Column(Integer, nullable = False, default = 50, server_default = "50")

    product = relationship("Product", back_populates = "stock", uselist = False, lazy = 'noload')

    def __repr__(self):
        return f"<Stock product_id = {self.product_id}, qty = {self.quantity}>"
    