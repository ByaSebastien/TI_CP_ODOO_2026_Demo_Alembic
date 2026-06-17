# STEP 4 - Corriger des données via Migration (UPDATE statements)

## 🎯 Scénario Production : "Les données dans le seed sont incorrectes !"

**Situation réelle :**
- ✅ Vous avez inséré les données de seed (STEP2)
- ❌ Vous découvrez que certaines valeurs sont **fausses**
- 🔄 Vous créez une migration pour **corriger** les données

**Exemples courants :**
- Prix incorrect (1299.99 au lieu de 1599.99)
- Description incomplète ou mal orthographiée
- Catégorie mal assignée
- Codes promo périmés

---

## **ÉTAPE 1 : Identifier les données incorrectes**

**Avant (données du seed incorrect) :**
```sql
SELECT * FROM product;

id | name               | price   | description
---|--------------------|---------|-----------------------------------------
1  | Laptop Dell XPS    | 1299.99 | Ordinateur portable 15 pouces...
2  | Souris Logitech    | 49.99   | Souris sans fil ergonomique
3  | T-Shirt Nike       | 29.99   | T-Shirt Nike blanc coton
```

**Problèmes identifiés :**
- ❌ Laptop : Prix trop bas (devrait être 1599.99)
- ❌ T-Shirt : Description incomplète (manque taille, matière)

---

## **ÉTAPE 2 : Créer une migration manuelle (pas autogenerate)**

```powershell
alembic revision -m "Fix incorrect seed data"
```

**Différence avec autogenerate :**
- ✅ `alembic revision --autogenerate` = détecte changements de SCHÉMA (colonnes, tables)
- ✅ `alembic revision` = crée une migration **vide** pour du custom SQL

**Fichier créé :** `afc561e454e2_fix_incorrect_seed_data.py` ✅

---

## **ÉTAPE 3 : Ajouter les UPDATE statements**

Modifiez la migration en ajoutant les corrections :

```python
def upgrade() -> None:
    """Fix incorrect seed data."""
    # UPDATE 1 : Corriger le prix du Laptop
    op.execute("""
        UPDATE product 
        SET price = 1599.99 
        WHERE name = 'Laptop Dell XPS'
    """)
    
    # UPDATE 2 : Corriger la description du T-Shirt
    op.execute("""
        UPDATE product 
        SET description = 'T-Shirt Nike blanc coton 100% - Taille M' 
        WHERE name = 'T-Shirt Nike'
    """)
```

**Important :**
- Utilisez `WHERE` pour cibler les bonnes lignes
- Une seule `UPDATE` par `op.execute()`
- Les commentaires expliquent chaque correction

---

## **ÉTAPE 4 : Ajouter le DOWNGRADE (inverse)**

**Critique !** Si on downgrade, il faut **revenir aux données d'origine** :

```python
def downgrade() -> None:
    """Revert data fixes."""
    # Revenir au prix original
    op.execute("""
        UPDATE product 
        SET price = 1299.99 
        WHERE name = 'Laptop Dell XPS'
    """)
    
    # Revenir à la description originale
    op.execute("""
        UPDATE product 
        SET description = 'T-Shirt Nike blanc coton' 
        WHERE name = 'T-Shirt Nike'
    """)
```

**Règle :**
```
upgrade()   : Applique les corrections → données justes
downgrade() : Revient à l'original   → données d'avant la migration
```

---

## **ÉTAPE 5 : Appliquer la migration**

```powershell
alembic upgrade head
```

**Résultat :**
```sql
SELECT * FROM product;

id | name               | price   | description
---|--------------------|---------|-----------------------------------------
1  | Laptop Dell XPS    | 1599.99 | Ordinateur portable 15 pouces... ← CORRIGÉ
2  | Souris Logitech    | 49.99   | Souris sans fil ergonomique
3  | T-Shirt Nike       | 29.99   | T-Shirt Nike blanc coton 100% - Taille M ← CORRIGÉ
```

✅ Les données sont à jour !

---

## **ÉTAPE 6 : Vérifier avec downgrade**

Pour tester que le downgrade fonctionne :

```powershell
alembic downgrade -1
```

**Résultat :**
```sql
SELECT * FROM product;

id | name               | price   | description
---|--------------------|---------|-----------------------------------------
1  | Laptop Dell XPS    | 1299.99 | Ordinateur portable 15 pouces... ← REVENU À L'ANCIEN
2  | Souris Logitech    | 49.99   | Souris sans fil ergonomique
3  | T-Shirt Nike       | 29.99   | T-Shirt Nike blanc coton ← REVENU À L'ANCIEN
```

**Re-appliquer :**
```powershell
alembic upgrade head
```

Les données reviennent aux **valeurs corrigées** ✅

---

## 🎓 Concepts clés

### Migration de données vs Migration de schéma

| Type | Exemple | Commande | Autogenerate |
|------|---------|----------|--------------|
| **Schéma** | Ajouter colonne | `op.add_column()` | ✅ Oui |
| **Schéma** | Supprimer colonne | `op.drop_column()` | ✅ Oui |
| **Données** | INSERT (seed) | `op.execute()` | ❌ Non |
| **Données** | UPDATE (correction) | `op.execute()` | ❌ Non |
| **Données** | DELETE (nettoyage) | `op.execute()` | ❌ Non |

---

### Migrations manuelles pour les données

**Quand utiliser `alembic revision` (pas autogenerate) :**

```python
# ✅ Corriger un prix
op.execute("""UPDATE product SET price = 1599.99 WHERE id = 1""")

# ✅ Migrer des données (ex: fusionner deux colonnes)
op.execute("""UPDATE users SET full_name = first_name || ' ' || last_name""")

# ✅ Supprimer des enregistrements obsolètes
op.execute("""DELETE FROM product WHERE price < 0""")

# ✅ Réinitialiser des séquences
op.execute("""SELECT setval('product_id_seq', MAX(id)) FROM product""")
```

---

### Patterns courants : UPDATE dans les migrations

#### Pattern 1 : Correction simple
```python
op.execute("""
    UPDATE table_name
    SET column = 'new_value'
    WHERE condition
""")
```

#### Pattern 2 : Mise à jour conditionnelle
```python
op.execute("""
    UPDATE product
    SET category = 'Electronics'
    WHERE name LIKE '%Laptop%'
""")
```

#### Pattern 3 : Migration de données (combiner deux colonnes)
```python
op.execute("""
    UPDATE users
    SET full_name = first_name || ' ' || last_name
    WHERE full_name IS NULL
""")
```

#### Pattern 4 : Correction en masse
```python
op.execute("""
    UPDATE product
    SET price = price * 1.1
    WHERE category = 'Electronics'
""")
```

---

### Historique complet des migrations

Votre projet a maintenant :

```
Migration 1 : Create ProductType and Product tables
Migration 2 : Add Stock table with One-to-One relationship
Migration 3 : Seed initial data
Migration 4 : Add critical_level column with default
Migration 5 : Add reorder_point column to stock              ← STEP3
Migration 6 : Remove reorder_point column from stock         ← STEP3
Migration 7 : Fix incorrect seed data                        ← STEP4
```

**Vous maîtrisez maintenant :**
- ✅ Créer des tables (STEP1)
- ✅ Créer des relationships (STEP2)
- ✅ Gérer les erreurs + rollback (STEP2)
- ✅ Ajouter + supprimer des colonnes (STEP3)
- ✅ Corriger les données (STEP4) ← **Vous êtes ici**

---

## 🚀 Prochaines étapes

**Modèles avancés à explorer :**

1. **User Model**
   - Authentification
   - One-to-Many avec Order

2. **Order Model**
   - Many-to-Many avec Product (via association table)
   - Transactions
   - Statuts (pending, completed, cancelled)

3. **Favoris (Many-to-Many)**
   - Users et Products
   - Association table `user_product_favorites`

4. **Migrations complexes**
   - Renommer une table
   - Changer un type de colonne
   - Ajouter des indexes pour performance

Continuons step by step ! 🎓
