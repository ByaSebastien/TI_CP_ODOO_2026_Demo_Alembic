# 📋 CHEAT SHEET - Alembic + SQLAlchemy Migration Reference

## 🚀 Commandes Alembic essentielles

### Initialisation
```powershell
# Initialiser Alembic dans le projet
alembic init alembic

# Configurer la connexion BD dans alembic.ini
# sqlalchemy.url = postgresql://user:password@localhost:5432/dbname
```

---

### Générer les migrations

```powershell
# Autogenerate (détecte les changements de schéma)
alembic revision --autogenerate -m "Description de la migration"

# Migration manuelle (pour custom SQL, data fixes)
alembic revision -m "Description manuelle"

# Voir les migrations générées
alembic history --verbose
```

---

### Appliquer / Annuler les migrations

```powershell
# Appliquer toutes les migrations jusqu'à la dernière
alembic upgrade head

# Appliquer une migration spécifique
alembic upgrade 837196c04b60

# Annuler la dernière migration
alembic downgrade -1

# Revenir à une version spécifique
alembic downgrade 3c96a2b2bb20

# Voir la version actuelle
alembic current
```

---

## 🏗️ Opérations Alembic courantes

### CRÉER une table

**Autogenerate (via modèle SQLAlchemy) :**
```python
# app/models/product_type.py
class ProductType(Base):
    __tablename__ = 'product_type'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(200))
```

**Migration générée :**
```python
op.create_table(
    'product_type',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=50), nullable=False),
    sa.Column('description', sa.String(length=200), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
)
```

---

### AJOUTER une colonne

**Modèle :**
```python
critical_level = Column(Integer, nullable=False, default=0)
```

**Migration :**
```python
op.add_column('stock', 
    sa.Column('critical_level', sa.Integer(), nullable=False, server_default='0'))
```

**Important :** `server_default='0'` pour les lignes existantes !

---

### SUPPRIMER une colonne

**Modèle :**
```python
# reorder_point = Column(Integer, default=50)  # Commentée
```

**Migration :**
```python
op.drop_column('stock', 'reorder_point')

# Downgrade : restaurer la colonne
op.add_column('stock', sa.Column('reorder_point', sa.Integer(), server_default='50'))
```

---

### RENOMMER une colonne

**Modèle :**
```python
location = Column(String(100))  # Avant : warehouse_location
```

**Migration (ÉDITER MANUELLEMENT) :**
```python
# ✅ BON
op.alter_column('stock', 'warehouse_location', new_column_name='location')

# ❌ MAUVAIS (perte de données)
op.add_column('stock', sa.Column('location', sa.String(100)))
op.drop_column('stock', 'warehouse_location')
```

---

### CHANGER le type d'une colonne

**Modèle :**
```python
from sqlalchemy import Numeric
quantity = Column(Numeric(10, 2), nullable=False, default=0)  # Avant : Integer
```

**Migration :**
```python
op.alter_column('stock', 'quantity',
    existing_type=sa.INTEGER(),
    type_=sa.Numeric(precision=10, scale=2),
    existing_nullable=False)
```

---

### AJOUTER un INDEX

**Modèle :**
```python
product_id = Column(Integer, ForeignKey('product.id'), nullable=False, unique=True, index=True)
```

**Migration :**
```python
op.create_index('ix_stock_product_id', 'stock', ['product_id'], unique=True)

# Downgrade
op.drop_index('ix_stock_product_id', table_name='stock')
```

---

### INSÉRER des données (SEED)

**Migration manuelle :**
```python
def upgrade() -> None:
    op.execute("""
        INSERT INTO product_type (name, description) VALUES
        ('Électronique', 'Produits électroniques'),
        ('Vêtements', 'Vêtements et accessoires')
    """)

def downgrade() -> None:
    op.execute("DELETE FROM product_type")
```

---

### CORRIGER les données (UPDATE)

**Migration manuelle :**
```python
def upgrade() -> None:
    op.execute("""
        UPDATE product 
        SET price = 1599.99 
        WHERE name = 'Laptop Dell XPS'
    """)

def downgrade() -> None:
    op.execute("""
        UPDATE product 
        SET price = 1299.99 
        WHERE name = 'Laptop Dell XPS'
    """)
```

---

### AJOUTER une contrainte UNIQUE

**Migration :**
```python
op.create_unique_constraint('uq_product_name', 'product', ['name'])

# Downgrade
op.drop_constraint('uq_product_name', 'product', type_='unique')
```

---

### AJOUTER une contrainte FOREIGN KEY

**Migration :**
```python
op.create_foreign_key(
    'fk_product_type_id',
    'product',
    'product_type',
    ['product_type_id'],
    ['id']
)

# Downgrade
op.drop_constraint('fk_product_type_id', 'product', type_='foreignkey')
```

---

## 🔗 Relationships SQLAlchemy

### One-to-Many
```python
# ProductType (parent)
class ProductType(Base):
    __tablename__ = 'product_type'
    id = Column(Integer, primary_key=True)
    products = relationship("Product", back_populates="product_type")

# Product (enfant)
class Product(Base):
    __tablename__ = 'product'
    id = Column(Integer, primary_key=True)
    product_type_id = Column(Integer, ForeignKey('product_type.id'), nullable=False)
    product_type = relationship("ProductType", back_populates="products")

# Usage
pt = ProductType.query.first()
pt.products  # ← Liste de Products
```

---

### One-to-One
```python
# Stock
class Stock(Base):
    __tablename__ = 'stock'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('product.id'), nullable=False, unique=True)
    product = relationship("Product", back_populates="stock", uselist=False)

# Product
class Product(Base):
    __tablename__ = 'product'
    id = Column(Integer, primary_key=True)
    stock = relationship("Stock", back_populates="product", uselist=False)

# Usage
product = Product.query.first()
product.stock  # ← UN SEUL objet Stock
```

**Clé : `unique=True` + `uselist=False`**

---

### Many-to-Many
```python
# Association table
user_product_favorites = Table(
    'user_product_favorites',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('product_id', Integer, ForeignKey('product.id'), primary_key=True)
)

# User
class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    favorites = relationship("Product", secondary=user_product_favorites)

# Product
class Product(Base):
    __tablename__ = 'product'
    id = Column(Integer, primary_key=True)
    favorited_by = relationship("User", secondary=user_product_favorites)

# Usage
user = User.query.first()
user.favorites  # ← Liste de Products favoris
```

---

## ⚠️ Erreurs courantes et solutions

### Erreur : "Column contains NULL values"
```
NotNullViolation: column "critical_level" contains null values
```

**Cause :** Vous ajoutez une colonne `nullable=False` sans default sur des lignes existantes.

**Solution :**
```python
# ❌ MAUVAIS
op.add_column('stock', sa.Column('critical_level', sa.Integer(), nullable=False))

# ✅ BON
op.add_column('stock', sa.Column('critical_level', sa.Integer(), nullable=False, server_default='0'))
```

---

### Erreur : "Cannot add a NOT NULL column with no default"
**Cause :** Même problème que ci-dessus.

**Solution :** Rollback et ajouter `server_default`.
```powershell
alembic downgrade -1
# Éditer la migration pour ajouter server_default='0'
alembic upgrade head
```

---

### Erreur : "Duplicate key value violates unique constraint"
```
Duplicate key value violates unique constraint "uq_product_name"
```

**Cause :** Vous ajoutez une constraint UNIQUE mais les données existent déjà avec des doublons.

**Solution :** Nettoyer les données d'abord.
```python
def upgrade() -> None:
    # Supprimer les doublons
    op.execute("""
        DELETE FROM product WHERE id NOT IN (
            SELECT MIN(id) FROM product GROUP BY name
        )
    """)
    # Ajouter la constraint
    op.create_unique_constraint('uq_product_name', 'product', ['name'])
```

---

### Erreur : "Migration already applied"
```
Target database is not up to date.
```

**Cause :** Une migration a été appliquée manuellement ou dans une autre branche.

**Solution :**
```powershell
alembic current  # Voir la version actuelle
alembic stamp 3c96a2b2bb20  # Forcer la version
alembic upgrade head  # Rattraper
```

---

## 📊 Structure de fichiers

```
TestAlembicAlchemy/
├── app/
│   ├── __init__.py
│   └── models/
│       ├── __init__.py
│       ├── product_type.py        # Base = declarative_base()
│       ├── product.py             # ProductType relationship
│       └── stock.py               # Product relationship
├── alembic/
│   ├── env.py                     # Configuration (import Base)
│   ├── alembic.ini               # DB URL
│   └── versions/
│       ├── xxxx_create_tables.py
│       ├── xxxx_add_stock.py
│       └── ...
├── config.py                      # DATABASE_URL
├── main.py                        # Tests/CRUD examples
├── SETUP.md                       # Étape 1-5
├── STEP1.md                       # ProductType + Product
├── STEP2.md                       # Stock + Erreur + Rollback
├── STEP3.md                       # Add + Remove colonne
├── STEP4.md                       # UPDATE data
├── STEP5.md                       # Rename + ALTER + INDEX
└── CHEAT_SHEET.md                 # ← Vous êtes ici
```

---

## 🎯 Workflow complet : Ajouter une nouvelle colonne

```powershell
# 1. Modifier le modèle
# email = Column(String(100))

# 2. Générer la migration
alembic revision --autogenerate -m "Add email to user"

# 3. Vérifier la migration (voir alembic/versions/xxxx_add_email.py)
# Si besoin, éditer manuellement (ex: ajouter server_default)

# 4. Appliquer
alembic upgrade head

# 5. Vérifier
alembic current
```

---

## 🎯 Workflow complet : Corriger des données

```powershell
# 1. Créer une migration manuelle
alembic revision -m "Fix incorrect prices"

# 2. Éditer la migration (upgrade + downgrade)
# op.execute("""UPDATE product SET price = ... WHERE ...""")

# 3. Appliquer
alembic upgrade head

# 4. Tester downgrade
alembic downgrade -1
alembic upgrade head
```

---

## 💡 Best Practices

### ✅ À FAIRE

```python
# 1. Toujours éditer le modèle d'abord
class Stock(Base):
    quantity = Column(Numeric(10, 2), default=0)

# 2. Générer la migration automatiquement
# alembic revision --autogenerate

# 3. Vérifier la migration générée
# Éditer si nécessaire (server_default, etc)

# 4. Appliquer
# alembic upgrade head

# 5. Tester le downgrade
# alembic downgrade -1
# alembic upgrade head
```

### ❌ À ÉVITER

```python
# ❌ Éditer la BD sans créer de migration
# (Cela va désynchroniser le code et la BD)

# ❌ Créer plusieurs migrations qui font la même chose
# (Consolider dans une seule)

# ❌ Ajouter NOT NULL sans server_default
op.add_column('table', sa.Column('col', sa.Integer(), nullable=False))
# ← Échoue si des lignes existent !

# ❌ Utiliser ADD + DROP au lieu d'ALTER_COLUMN
op.add_column(...)
op.drop_column(...)
# ← Perte de données !
```

---

## 📚 Ressources

- **Alembic Docs :** https://alembic.sqlalchemy.org/
- **SQLAlchemy Docs :** https://docs.sqlalchemy.org/
- **PostgreSQL Docs :** https://www.postgresql.org/docs/

---

## 🎓 Résumé : Vous maîtrisez

✅ Alembic init + configuration  
✅ Générer et appliquer les migrations  
✅ CREATE, ALTER, DROP colonnes  
✅ Renommer colonnes/tables  
✅ Changer les types  
✅ Ajouter des INDEX  
✅ INSERT, UPDATE, DELETE data  
✅ One-to-One, One-to-Many, Many-to-Many  
✅ Gérer les erreurs et rollback  
✅ Best practices en production  

**Vous êtes prêt à gérer les migrations en production ! 🚀**
