# STEP 2 - Créer STOCK (One-to-One) + Erreur + Rollback + Correction

## 🎯 Workflow complet : Du modèle à la correction

---

## **ÉTAPE 1 : Créer le modèle Stock**

### Concept : One-to-One Relationship

**One-to-One** = Un Product a UN SEUL Stock

Exemple :
```
Product (Laptop Dell XPS) ←→ Stock (50 units en warehouse A)
Product (iPhone 15)       ←→ Stock (200 units en warehouse B)
```

### Fichier : `app/models/stock.py`

```python
# Imports nécessaires
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .product_type import Base

class Stock(Base):
    __tablename__ = 'stock'
    
    # COLONNES :
    id = Column(Integer, primary_key=True)
    
    # Clé étrangère UNIQUE = One-to-One
    # unique=True signifie que chaque Product n'a qu'UN SEUL Stock
    product_id = Column(Integer, ForeignKey('product.id'), nullable=False, unique=True)
    
    # Quantité en stock
    quantity = Column(Integer, nullable=False, default=0)
    
    # Localisation physique
    warehouse_location = Column(String(100))
    
    # Date de dernière mise à jour
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # RELATIONS :
    # uselist=False = ce n'est pas une liste, c'est UN SEUL objet (One-to-One)
    product = relationship("Product", back_populates="stock", uselist=False)
    
    def __repr__(self):
        return f"<Stock product_id={self.product_id}, qty={self.quantity}>"
```

**Concept clé :**
- `unique=True` sur la FK = One-to-One
- `uselist=False` = relation retourne UN objet, pas une liste

---

## **ÉTAPE 2 : Ajouter la relation inverse dans Product**

Modifiez `app/models/product.py` pour que Product connaisse son Stock :

```python
# Ajouter cette relation dans la classe Product :
stock = relationship("Stock", back_populates="product", uselist=False)
```

**Résultat :**
```python
product = Product.query.first()
print(product.stock)  # ← Accès direct au Stock
```

---

## **ÉTAPE 3 : Mettre à jour les imports**

Modifiez `app/models/__init__.py` :

```python
from .product_type import ProductType
from .product import Product
from .stock import Stock

__all__ = ["ProductType", "Product", "Stock"]
```

---

## **ÉTAPE 4 : Générer et appliquer la migration Stock**

```powershell
# Générer
alembic revision --autogenerate -m "Add Stock table with One-to-One relationship to Product"

# Appliquer
alembic upgrade head
```

**Résultat :** Table `stock` créée dans PostgreSQL ✅

---

## **ÉTAPE 5 : Insérer les données de test (SEED)**

Créez une migration manuelle pour seed les données :

```powershell
alembic revision -m "Seed initial data for ProductType, Product, and Stock"
```

### Fichier de migration : `upgrade()`

```python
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
        INSERT INTO stock (product_id, quantity, warehouse_location, last_updated) VALUES
        (1, 15, 'Warehouse A - Rack 3', NOW()),
        (2, 150, 'Warehouse B - Rack 1', NOW()),
        (3, 500, 'Warehouse C - Rack 5', NOW())
    """)
```

### Fichier de migration : `downgrade()`

```python
def downgrade() -> None:
    """Delete seeded data."""
    op.execute("DELETE FROM stock")
    op.execute("DELETE FROM product")
    op.execute("DELETE FROM product_type")
```

Appliquez :
```powershell
alembic upgrade head
```

**Résultat :** 3 ProductType, 3 Product, 3 Stock insérés ✅

---

## **ÉTAPE 6 : Créer volontairement UNE ERREUR**

Modifiez `app/models/stock.py` et ajoutez une colonne problématique :

```python
# ERREUR VOLONTAIRE !
# nullable=False sans default
critical_level = Column(Integer, nullable=False)
```

**Pourquoi c'est une erreur ?**
- Les 3 lignes de stock existent déjà
- Cette colonne est `nullable=False` (obligatoire)
- Pas de valeur par défaut
- PostgreSQL ne peut pas remplir cette colonne ! ❌

---

## **ÉTAPE 7 : Générer la migration avec l'erreur**

```powershell
alembic revision --autogenerate -m "Add critical_level column to stock"
```

Cela crée un fichier de migration avec :
```python
op.add_column('stock', sa.Column('critical_level', sa.Integer(), nullable=False))
```

---

## **ÉTAPE 8 : Appliquer la migration (elle va ÉCHOUER) ❌**

```powershell
alembic upgrade head
```

**Erreur attendue :**
```
psycopg2.errors.NotNullViolation: column "critical_level" of relation "stock" contains null values
```

**Explication :**
PostgreSQL refuse d'ajouter une colonne NOT NULL sans default quand des lignes existent déjà.

---

## **ÉTAPE 9 : ROLLBACK (annuler la migration) 🔄**

```powershell
alembic downgrade -1
```

**Qu'est-ce qui se passe ?**
- Revient à la version précédente
- La colonne `critical_level` est supprimée
- On est back au bon état ✅

---

## **ÉTAPE 10 : CORRIGER l'erreur**

Modifiez `app/models/stock.py` en ajoutant un default :

```python
# COLONNE CORRIGÉE !
# Ajout d'un default pour que les lignes existantes aient une valeur
critical_level = Column(Integer, nullable=False, default=0)
```

---

## **ÉTAPE 11 : Générer une NOUVELLE migration (corrigée)**

```powershell
alembic revision --autogenerate -m "Add critical_level column with default to stock"
```

**IMPORTANT :** Alembic génère :
```python
op.add_column('stock', sa.Column('critical_level', sa.Integer(), nullable=False))
```

Mais il faut **éditer manuellement** pour ajouter le default :
```python
op.add_column('stock', sa.Column('critical_level', sa.Integer(), nullable=False, server_default='0'))
```

**Pourquoi ?**
- `default=0` dans le modèle Python = pour les futures insertions
- `server_default='0'` dans la migration = pour les lignes existantes ✅

---

## **ÉTAPE 12 : Appliquer la NOUVELLE migration (corrigée) ✅**

```powershell
alembic upgrade head
```

**Cette fois-ci, ça fonctionne !**

PostgreSQL va :
1. Ajouter la colonne `critical_level`
2. Remplir toutes les lignes existantes avec la valeur `0`
3. Ajouter la contrainte NOT NULL

**Résultat :** ✅ Migration appliquée avec succès !

---

## 🎓 Concepts clés

### One-to-One Relationship
```python
# Dans Product
stock = relationship("Stock", back_populates="product", uselist=False)

# Dans Stock
product = relationship("Product", back_populates="stock", uselist=False)

# Utilisation :
product.stock  # ← UN seul objet Stock
stock.product  # ← UN seul objet Product
```

### Erreur courante : Contrainte NOT NULL
```
❌ ERREUR : Ajouter une colonne NOT NULL sans default
            quand des lignes existent déjà

✅ SOLUTION : Ajouter server_default='0' à la migration
```

### Workflow de correction
```
Code Python (modèle) 
    ↓
alembic revision --autogenerate
    ↓
Éditer manuelle la migration (ajouter server_default)
    ↓
alembic upgrade head
    ↓
Migration appliquée ✅
```

### ROLLBACK en cas d'erreur
```
alembic downgrade -1      # Revenir à la version précédente
Corriger le problème
alembic revision --autogenerate
alembic upgrade head      # Réappliquer
```

---

## ✅ Prochaines étapes

Ajouter les autres modèles :
- User
- Order (Many-to-Many avec Product)
- Relations Many-to-Many pour les favoris

Même processus à chaque fois !
