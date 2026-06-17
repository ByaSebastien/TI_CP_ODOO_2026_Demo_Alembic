# STEP 3 - Ajouter puis SUPPRIMER une colonne (Workflow réaliste)

## 🎯 Scénario Production : "Oups, c'était une mauvaise idée !"

En production, il arrive souvent que :
1. ✅ On ajoute une colonne (bonne intention)
2. ❌ On réalise que ce n'était pas utile
3. 🔄 On crée une migration pour la supprimer

**C'est exactement ce qu'on va montrer !**

---

## **ÉTAPE 1 : Ajouter une colonne au modèle**

Modifiez `app/models/stock.py` et ajoutez :

```python
# Ajouter après last_updated :
reorder_point = Column(Integer, default=50)  # Seuil de réapprovisionnement
```

**Raison :** On pense que `reorder_point` sera utile pour alerter quand le stock est bas.

**Code complet :**
```python
last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
reorder_point = Column(Integer, default=50)  # ← NOUVELLE COLONNE

critical_level = Column(Integer, nullable=False, default=0)
```

---

## **ÉTAPE 2 : Générer la migration**

```powershell
alembic revision --autogenerate -m "Add reorder_point column to stock"
```

**Qu'Alembic génère :**
```python
def upgrade() -> None:
    op.add_column('stock', sa.Column('reorder_point', sa.Integer(), server_default='50'))

def downgrade() -> None:
    op.drop_column('stock', 'reorder_point')
```

**Fichier créé :** `837196c04b60_add_reorder_point_column_to_stock.py` ✅

---

## **ÉTAPE 3 : Appliquer la migration**

```powershell
alembic upgrade head
```

**Résultat :**
- PostgreSQL ajoute la colonne `reorder_point` à la table `stock`
- Les 3 lignes existantes reçoivent la valeur `50`
- Migration enregistrée dans `alembic_version`

**État de la BD :**
```
stock table :
- id
- product_id
- quantity
- warehouse_location
- last_updated
- critical_level
- reorder_point  ← ✅ AJOUTÉE
```

---

## **ÉTAPE 4 : Réaliser que c'était une mauvaise idée 😅**

Après quelques jours, on se rend compte que :
- `reorder_point` n'est **jamais utilisé** dans le code
- C'était une colonne inutile
- Il faut la **supprimer** pour garder le schéma propre

**Décision :** On crée une migration pour la supprimer !

---

## **ÉTAPE 5 : Supprimer la colonne du modèle**

Modifiez `app/models/stock.py` et **commentez** la ligne :

```python
# reorder_point : seuil de réapprovisionnement
# reorder_point = Column(Integer, default=50)  ← COMMENTÉE
```

**Raison :** La colonne n'existe plus dans le code Python, donc elle ne doit plus exister dans la BD non plus.

---

## **ÉTAPE 6 : Générer la migration de suppression**

```powershell
alembic revision --autogenerate -m "Remove reorder_point column from stock"
```

**Qu'Alembic détecte :**
- `reorder_point` existe dans la BD (migration précédente)
- `reorder_point` n'existe plus dans le code
- Alembic génère automatiquement `op.drop_column()`

**Qu'Alembic génère :**
```python
def upgrade() -> None:
    op.drop_column('stock', 'reorder_point')

def downgrade() -> None:
    op.add_column('stock', sa.Column('reorder_point', sa.Integer(), server_default='50'))
```

**Fichier créé :** `3c96a2b2bb20_remove_reorder_point_column_from_stock.py` ✅

---

## **ÉTAPE 7 : Appliquer la migration de suppression**

```powershell
alembic upgrade head
```

**Résultat :**
- PostgreSQL exécute `op.drop_column('stock', 'reorder_point')`
- La colonne `reorder_point` disparaît complètement
- La BD est à nouveau en sync avec le code Python

**État final de la BD :**
```
stock table :
- id
- product_id
- quantity
- warehouse_location
- last_updated
- critical_level
(reorder_point ❌ SUPPRIMÉE)
```

---

## 🎓 Concepts clés

### Opérations Alembic courantes

| Opération | Code | Exemple |
|-----------|------|---------|
| **Ajouter une colonne** | `op.add_column()` | `op.add_column('stock', sa.Column('reorder_point', sa.Integer(), server_default='50'))` |
| **Supprimer une colonne** | `op.drop_column()` | `op.drop_column('stock', 'reorder_point')` |
| **Modifier une colonne** | `op.alter_column()` | `op.alter_column('stock', 'quantity', new_column_name='qty')` |
| **Ajouter une contrainte** | `op.create_constraint()` | `op.create_unique_constraint('uq_email', 'users', ['email'])` |
| **Supprimer une contrainte** | `op.drop_constraint()` | `op.drop_constraint('uq_email', 'users')` |

---

### Synchronisation Code ↔ BD

**Règle d'or :**
```
Modèle Python (app/models/stock.py)
              ↓
         doit être en SYNC avec
              ↓
Base de données (PostgreSQL)
```

**Si c'est pas en sync :**
```
1. Modifier le modèle Python
2. alembic revision --autogenerate
3. alembic upgrade head (ou downgrade)
4. ✅ Code et BD en sync
```

---

### Cycle de vie : Add + Remove

```
Migration 1 : ADD reorder_point
│
├─ Code : reorder_point = Column(...)
├─ BD : Colonne ajoutée
└─ Version : 837196c04b60

    ↓ (Plus tard)

Migration 2 : REMOVE reorder_point
│
├─ Code : # reorder_point = Column(...) [commentée]
├─ BD : Colonne supprimée
└─ Version : 3c96a2b2bb20

✅ Cycle complet : ajout → suppression
```

---

### Downgrade : comment revenir en arrière

**Downgrade d'une seule migration :**
```powershell
alembic downgrade -1
```

**Avant :** Migration 2 (REMOVE) appliquée
```
stock : id, product_id, quantity, warehouse_location, last_updated, critical_level
```

**Après :** Migration 1 (ADD) appliquée
```
stock : id, product_id, quantity, warehouse_location, last_updated, critical_level, reorder_point ← Restaurée !
```

**L'opération inverse de `op.drop_column()` dans downgrade() :**
```python
# Dans la migration 2 (REMOVE)
def downgrade() -> None:
    # Cela rétablit la colonne avec sa valeur par défaut
    op.add_column('stock', sa.Column('reorder_point', sa.Integer(), server_default='50'))
```

---

### Différence : add_column vs drop_column

```python
# ADD : Ajouter une colonne
op.add_column('stock', sa.Column('reorder_point', sa.Integer(), server_default='50'))

# REMOVE : Supprimer une colonne
op.drop_column('stock', 'reorder_point')

# Important : ADD en upgrade() → DROP en downgrade()
#            DROP en upgrade() → ADD en downgrade()
```

---

## 📊 Historique des migrations

Votre projet a maintenant :

```
Migration 1 : Create ProductType and Product tables
Migration 2 : Add Stock table with One-to-One relationship
Migration 3 : Seed initial data
Migration 4 : Add critical_level column with default
Migration 5 : Add reorder_point column to stock              ← STEP3
Migration 6 : Remove reorder_point column from stock         ← STEP3
```

**Vous pouvez naviguer entre n'importe quelle version :**
```powershell
alembic current                    # Voir la version actuelle
alembic history --verbose          # Voir tout l'historique
alembic upgrade 837196c04b60       # Revenir à la migration 5
alembic downgrade -1               # Annuler la dernière migration
```

---

## ✅ Prochaines étapes

Scénarios avancés à explorer :

1. **Renommer une colonne**
   - `alembic.op.alter_column()` avec `new_column_name`

2. **Modifier un type de colonne**
   - Ex: Integer → String

3. **Ajouter des contraintes**
   - Unique, Check, Index

4. **Many-to-Many relationships**
   - Association table + migrations

5. **User et Order models**
   - Relations complexes

Continuons step by step ! 🚀
