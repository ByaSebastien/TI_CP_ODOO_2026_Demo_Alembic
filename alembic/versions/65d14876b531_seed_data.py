"""Seed data

Revision ID: 65d14876b531
Revises: d2442bddec8f
Create Date: 2026-06-17 11:24:09.561886

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '65d14876b531'
down_revision: Union[str, Sequence[str], None] = 'd2442bddec8f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Insert initial data."""
    # INSERT ProductType
    op.execute("""
        INSERT INTO product_type (name, description) VALUES
        ('Électronique', 'Produits électroniques et informatiques'),
        ('Vêtements', 'Vêtements et accessoires')
    """)
    
    # INSERT Products
    op.execute("""
        INSERT INTO product (name, description, price, product_type_id, created_at) VALUES
        ('Laptop Dell XPS', 'Ordinateur portable 15 pouces haute performance', 1299.99, 1, NOW()),
        ('Souris Logitech', 'Souris sans fil ergonomique', 49.99, 1, NOW()),
        ('T-Shirt Nike', 'T-Shirt Nike blanc coton', 29.99, 2, NOW())
    """)
    
    # INSERT Stocks
    op.execute("""
        INSERT INTO stock (product_id, quantity, last_updated) VALUES
        (1, 15, NOW()),
        (2, 150, NOW()),
        (3, 500, NOW())
    """)

def downgrade() -> None:
    """Delete seeded data."""
    op.execute("TRUNCATE TABLE stock")
    op.execute("TRUNCATE TABLE product")
    op.execute("TRUNCATE TABLE product_type")