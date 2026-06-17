from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.base import Base

class Product(Base):

    __tablename__ = "product"

    id = Column(Integer, primary_key = True)

    name = Column(String(100), nullable = False)

    description = Column(String(255))

    price = Column(Float, nullable = False)

    product_type_id = Column(Integer, ForeignKey('product_type.id'), nullable = False)

    created_at = Column(DateTime, default = datetime.now)

    product_type = relationship("ProductType", back_populates = "products", lazy='noload')

    stock = relationship("Stock", back_populates = "product", uselist = False, lazy='noload')

    def __repr__(self):
        return f"<Product {self.name}"