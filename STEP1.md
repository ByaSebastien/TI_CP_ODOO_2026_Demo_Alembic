# STEP 1 - Créer le premier modèle PRODUCT avec CRUD

## 🎯 Récapitulatif des étapes 6-11

---

## **ÉTAPE 6 : Restructurer en `app/` + créer les modèles**

### Structure créée :
```
app/
├── __init__.py
└── models/
    ├── __init__.py
    ├── product_type.py
    └── product.py
```

### Fichiers créés :

**`app/models/product_type.py`** - Définit la table ProductType
```python
# ProductType représente une catégorie de produit
# Exemple : "Électronique", "Vêtements", etc.
class ProductType(Base):
    __tablename__ = 'product_type'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)
    description = Column(String(255))
    
    # Relation : ProductType possède plusieurs Products
    products = relationship("Product", back_populates="product_type")
```

**`app/models/product.py`** - Définit la table Product
```python
# Product représente un produit à vendre
# Exemple : "Laptop Dell XPS", "Tee-shirt Nike", etc.
class Product(Base):
    __tablename__ = 'product'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    price = Column(Float, nullable=False)
    
    # Clé étrangère : chaque Product appartient à UN ProductType
    product_type_id = Column(Integer, ForeignKey('product_type.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relation : accès facile au ProductType associé
    product_type = relationship("ProductType", back_populates="products")
```

**Concepts clés :**
- `ForeignKey` = lien entre Product et ProductType (One-to-Many)
- `relationship` = navigation facile entre les objets

---

## **ÉTAPE 7 : Configurer Alembic pour utiliser les modèles**

Modifiez `alembic/env.py` :

```python
# Au lieu de :
target_metadata = None

# Écrivez :
from app.models.product_type import Base

# Alembic va utiliser Base pour générer les migrations
target_metadata = Base.metadata
```

**Pourquoi ?**
Alembic doit savoir où trouver vos modèles pour générer les migrations SQL automatiquement.

---

## **ÉTAPE 7bis : Créer la base de données PostgreSQL**

```powershell
# Ouvrir PostgreSQL
psql -U postgres

# Créer la base
CREATE DATABASE ecommerce;

# Vérifier
\l

# Quitter
\q
```

---

## **ÉTAPE 8 : Générer la première migration**

```powershell
alembic revision --autogenerate -m "Create ProductType and Product tables"
```

**Qu'est-ce qui se passe ?**
- Alembic scanne vos modèles Python
- Génère un fichier SQL (dans `alembic/versions/`)
- Ce fichier décrit les changements à faire

---

## **ÉTAPE 9 : Appliquer les migrations**

```powershell
alembic upgrade head
```

**Qu'est-ce qui se passe ?**
- Exécute le fichier SQL généré
- Les tables `product_type` et `product` sont créées dans PostgreSQL

---

## **ÉTAPE 10 : Créer le CRUD (ProductRepository)**

Créez `app/repositories/product_repository.py` :

**Concepts CRUD :**

1. **CREATE** - Créer un nouveau produit
```python
def create_product(db: Session, name: str, description: str, price: float, product_type_id: int) -> Product:
    new_product = Product(name=name, description=description, price=price, product_type_id=product_type_id)
    db.add(new_product)      # Ajouter à la session
    db.commit()              # Sauvegarder dans la BD
    db.refresh(new_product)  # Recharger (pour avoir l'ID auto-généré)
    return new_product
```

2. **READ** - Lire les données
```python
def get_product(db: Session, product_id: int) -> Product:
    return db.query(Product).filter(Product.id == product_id).first()

def get_all_products(db: Session) -> list[Product]:
    return db.query(Product).all()
```

3. **UPDATE** - Modifier un produit
```python
def update_product(db: Session, product_id: int, name: str = None, price: float = None) -> Product:
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        if name is not None:
            product.name = name
        if price is not None:
            product.price = price
        db.commit()
        db.refresh(product)
    return product
```

4. **DELETE** - Supprimer un produit
```python
def delete_product(db: Session, product_id: int) -> bool:
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        db.delete(product)
        db.commit()
        return True
    return False
```

**Pattern Repository :**
- Centralise la logique d'accès aux données
- Facilite les tests et maintenabilité

---

## **ÉTAPE 11 : Créer main.py pour tester**

Fichier `main.py` à la racine du projet avec les tests de tous les opérations CRUD :

1. Crée un ProductType
2. Crée un Product (CREATE)
3. Lit le Product par ID (READ)
4. Lit TOUS les Products
5. Modifie le Product (UPDATE)
6. Supprime le Product (DELETE)

### Pour exécuter les tests :
```powershell
python main.py
```

Résultat attendu :
```
==================================================
TEST CRUD - Product
==================================================

✅ TOUS LES TESTS SONT PASSÉS !
```

---

## 🎓 Concepts clés expliqués

### Session SQLAlchemy
```python
db = Session()  # Une "conversation" avec la BD
db.add()        # Ajouter un objet
db.commit()     # Sauvegarder les changements
db.refresh()    # Recharger depuis la BD
db.close()      # Fermer la conversation
```

### Query (requête)
```python
db.query(Product)                           # Requête sur Product
    .filter(Product.id == 1)                # Condition WHERE
    .first()                                # Obtenir le premier résultat
    .all()                                  # Obtenir tous les résultats
```

### Migrations Alembic
```
Vous modifiez les modèles Python
        ↓
alembic revision --autogenerate     (crée le changement SQL)
        ↓
alembic upgrade head                (applique le changement)
        ↓
PostgreSQL reçoit les nouvelles tables
```

---

## ✅ Prochaines étapes

Une fois que vous comprenez Product, vous pourrez ajouter :
- User (modèle + CRUD)
- Stock (One-to-One avec Product)
- Order (Many-to-Many avec Product)
- Relations Many-to-Many pour les favoris

Chaque fois :
1. Ajouter le modèle
2. `alembic revision --autogenerate`
3. `alembic upgrade head`
4. Créer les fonctions CRUD
5. Tester dans main.py
