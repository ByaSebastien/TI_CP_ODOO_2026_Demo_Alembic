# STEP 5 - Migrations Complexes (Rename, ALTER COLUMN, INDEX)

## 🎯 Opérations avancées d'Alembic

**Dans ce STEP, vous découvrez :**
- ✅ Renommer une colonne (ALTER COLUMN)
- ✅ Changer le type d'une colonne (Integer → Numeric)
- ✅ Ajouter des INDEX pour la performance

---

## **ÉTAPE 1 : Renommer une colonne**

### Concept
Parfois, le nom d'une colonne ne correspond plus au contexte. Ex: `warehouse_location` → `location` (plus court, plus clair).

### Fichier : `app/models/stock.py`

Avant :
```python
warehouse_location = Column(String(100))
```

Après :
```python
location = Column(String(100))  # Renommé de warehouse_location
```

---

### Générer la migration

```powershell
alembic revision --autogenerate -m "Rename warehouse_location to location in stock table"
```

### Ce que Alembic génère (INCORRECT) ❌

```python
def upgrade() -> None:
    op.add_column('stock', sa.Column('location', sa.String(length=100), nullable=True))
    op.drop_column('stock', 'warehouse_location')
```

**Problème :**
- ❌ Ajoute une colonne VIDE
- ❌ Puis supprime l'ancienne colonne
- ❌ Perte de données !

### La bonne syntaxe (CORRECT) ✅

**Éditez la migration manuellement :**

```python
def upgrade() -> None:
    """Upgrade schema - rename warehouse_location to location."""
    op.alter_column('stock', 'warehouse_location', new_column_name='location')


def downgrade() -> None:
    """Downgrade schema - revert location to warehouse_location."""
    op.alter_column('stock', 'location', new_column_name='warehouse_location')
```

**Avantages :**
- ✅ Les données se conservent
- ✅ Une seule opération (pas ADD + DROP)
- ✅ Les indexes/FK restent intacts
- ✅ Plus rapide en production

### Appliquer

```powershell
alembic upgrade head
```

**Résultat :** Colonne renommée proprement ! ✅

---

## **ÉTAPE 2 : Changer le type d'une colonne**

### Concept
Votre BD évolue. Par exemple, `quantity` doit maintenant accepter des **décimales** (10.5 au lieu de 10).

### Fichier : `app/models/stock.py`

Avant :
```python
quantity = Column(Integer, nullable=False, default=0)
```

Après :
```python
from sqlalchemy import Numeric

quantity = Column(Numeric(10, 2), nullable=False, default=0)
# 10 chiffres total, 2 après la virgule
# Ex: 12345678.90
```

---

### Générer la migration

```powershell
alembic revision --autogenerate -m "Change quantity column type from Integer to Numeric in stock"
```

### Ce que Alembic génère (CORRECT) ✅

```python
def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column('stock', 'quantity',
               existing_type=sa.INTEGER(),
               type_=sa.Numeric(precision=10, scale=2),
               existing_nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column('stock', 'quantity',
               existing_type=sa.Numeric(precision=10, scale=2),
               type_=sa.INTEGER(),
               existing_nullable=False)
```

**Syntaxe :**
- `existing_type=` : l'ancien type (pour PostgreSQL)
- `type_=` : le nouveau type
- `existing_nullable=` : si la colonne peut être NULL

### Appliquer

```powershell
alembic upgrade head
```

**Qu'est-ce qui se passe :**
- PostgreSQL convertit `15` → `15.00`
- Tous les Integer deviennent Numeric
- Les données restent cohérentes

**Résultat :** Type changé ! ✅

---

## **ÉTAPE 3 : Ajouter un INDEX**

### Concept
Les **INDEX** accélèrent les recherches. Exemple : si vous cherchez souvent par `product_id`, un index rend la recherche 10-100x plus rapide.

**Types d'index :**
- `index=True` : index normal (recherches rapides)
- `unique=True` : index UNIQUE (pas de doublons) ← One-to-One
- `primary_key=True` : index PRIMARY KEY

### Fichier : `app/models/stock.py`

Avant :
```python
product_id = Column(Integer, ForeignKey('product.id'), nullable=False, unique=True)
```

Après :
```python
product_id = Column(Integer, ForeignKey('product.id'), nullable=False, unique=True, index=True)
```

**Note :** `unique=True` crée déjà un index, mais `index=True` le rend explicite.

---

### Générer la migration

```powershell
alembic revision --autogenerate -m "Add index on product_id column in stock"
```

### Ce que Alembic génère

```python
def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint(op.f('stock_product_id_key'), 'stock', type_='unique')
    op.create_index(op.f('ix_stock_product_id'), 'stock', ['product_id'], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_stock_product_id'), table_name='stock')
    op.create_unique_constraint(op.f('stock_product_id_key'), 'stock', ['product_id'], 
                               postgresql_nulls_not_distinct=False)
```

**Explication :**
1. `op.drop_constraint()` : Supprime l'ancienne constraint unique
2. `op.create_index()` : Crée un nouveau index unique (plus performant)
3. `downgrade()` : Revient à l'ancienne constraint

### Appliquer

```powershell
alembic upgrade head
```

**Résultat :** Index créé ! ✅

---

## 🎓 Opérations Alembic courantes

| Opération | Code Alembic | Usage |
|-----------|--------------|-------|
| **Renommer colonne** | `op.alter_column(..., new_column_name=...)` | Refactoring |
| **Changer type** | `op.alter_column(..., type_=...)` | BD évolue |
| **Ajouter index** | `op.create_index(...)` | Performance |
| **Supprimer index** | `op.drop_index(...)` | Cleanup |
| **Renommer table** | `op.rename_table(...)` | Refactoring |
| **Ajouter constraint** | `op.create_unique_constraint(...)` | Intégrité |
| **Supprimer constraint** | `op.drop_constraint(...)` | Cleanup |

---

## 🚀 Quand utiliser ALTER COLUMN vs ADD/DROP

### ❌ MAUVAIS (Perte de données)
```python
op.add_column('stock', sa.Column('location', sa.String(100)))
op.drop_column('stock', 'warehouse_location')
```

### ✅ BON (Préserve les données)
```python
op.alter_column('stock', 'warehouse_location', new_column_name='location')
```

---

## 📋 Résumé : Migrations appliquées

Votre projet a maintenant :

```
Migration 1 : Create ProductType and Product tables
Migration 2 : Add Stock table with One-to-One relationship
Migration 3 : Seed initial data
Migration 4 : Add critical_level column with default
Migration 5 : Add reorder_point column to stock
Migration 6 : Remove reorder_point column from stock
Migration 7 : Fix incorrect seed data
Migration 8 : Rename warehouse_location to location          ← STEP5
Migration 9 : Change quantity column type to Numeric         ← STEP5
Migration 10: Add index on product_id column                 ← STEP5
```

**Vous maîtrisez maintenant :**
- ✅ Créer des tables (STEP1)
- ✅ Créer des relationships (STEP2)
- ✅ Gérer les erreurs + rollback (STEP2)
- ✅ Ajouter + supprimer des colonnes (STEP3)
- ✅ Corriger les données (STEP4)
- ✅ Migrations complexes (STEP5) ← **Vous êtes ici**

---

## 🎓 Erreurs courantes et solutions

### Erreur : "Column type change unsupported"
```
Error: Unsupported type conversion Integer -> String
```

**Solution :**
```python
# Créer une colonne temporaire
op.add_column('stock', sa.Column('quantity_str', sa.String(100)))

# Copier et convertir les données
op.execute("UPDATE stock SET quantity_str = CAST(quantity AS VARCHAR)")

# Supprimer l'ancienne colonne
op.drop_column('stock', 'quantity')

# Renommer la temporaire
op.alter_column('stock', 'quantity_str', new_column_name='quantity')
```

### Erreur : "Index already exists"
```
Index "ix_product_id" already exists
```

**Solution :**
- Vérifiez que la migration n'a pas déjà été appliquée
- `alembic current` pour voir la version actuelle
- `alembic downgrade -1` puis `alembic upgrade head`

---

## 🎓 Performance : Quand ajouter un INDEX ?

### ✅ AJOUTER un index si :
- Vous cherchez souvent par cette colonne
- La colonne est utilisée dans les WHERE clauses
- La table a + de 10,000 lignes
- Vous triez par cette colonne (ORDER BY)

### ❌ NE PAS ajouter d'index si :
- La table est petite (< 1000 lignes)
- La colonne a peu de valeurs uniques
- Elle change constamment (INSERT/UPDATE/DELETE)

### Exemple : Quand ajouter un index

```python
# ✅ BON : Vous cherchez par email souvent
email = Column(String(100), index=True)

# ✅ BON : Vous filtrez souvent par status
status = Column(String(20), index=True)

# ❌ MAUVAIS : UUID primaire (déjà indexé)
id = Column(UUID, primary_key=True, index=True)  # Redondant
```

---

## Prochaine étape : CHEAT SHEET

Un fichier de référence rapide avec toutes les commandes + patterns vus ! 🚀
