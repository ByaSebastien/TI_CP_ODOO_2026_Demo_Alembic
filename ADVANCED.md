# 🚀 ADVANCED - Au-delà des migrations basiques

Vous maîtrisez les migrations ! Voici les **concepts avancés** que vous rencontrerez en production.

---

## 📚 Table des matières

1. **Many-to-Many Relationships**
2. **Déploiement en Production**
3. **Cas Réels Complexes**
4. **Performance & Optimization**
5. **Stratégies de Migration**

---

## 1️⃣ Many-to-Many Relationships

### Concept : L'association table

**Scénario :** Un User peut avoir plusieurs Products favoris. Un Product peut être favori de plusieurs Users.

```
User ←→ Product
(Many) ←→ (Many)

Sans association table : IMPOSSIBLE
Avec association table : ✅ POSSIBLE
```

### Architecture avec association table

```mermaid
erDiagram
    USER ||--o{ USER_PRODUCT_FAVORITES : creates
    PRODUCT ||--o{ USER_PRODUCT_FAVORITES : has
    
    USER {
        int id PK
        string email UK
        string username
    }
    
    USER_PRODUCT_FAVORITES {
        int user_id PK,FK
        int product_id PK,FK
        datetime added_at
    }
    
    PRODUCT {
        int id PK
        string name
        float price
    }
```

### Modèle SQLAlchemy (exemple)

```python
# Pas dans le code actuel, mais voici comment faire :

from sqlalchemy import Table

# Association table
user_product_favorites = Table(
    'user_product_favorites',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('product_id', Integer, ForeignKey('product.id'), primary_key=True),
    Column('added_at', DateTime, default=datetime.utcnow)
)

class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True, nullable=False)
    username = Column(String(50), nullable=False)
    
    # Relationship Many-to-Many
    favorites = relationship(
        "Product",
        secondary=user_product_favorites,
        backref="favorited_by"
    )

class Product(Base):
    __tablename__ = 'product'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
```

### Migration générée

```python
# alembic revision --autogenerate -m "Create user and user_product_favorites tables"

def upgrade() -> None:
    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=100), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    
    op.create_table(
        'user_product_favorites',
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['product_id'], ['product.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('user_id', 'product_id')
    )

def downgrade() -> None:
    op.drop_table('user_product_favorites')
    op.drop_table('user')
```

### Utilisation

```python
# Ajouter un favori
user = User.query.first()
product = Product.query.first()
user.favorites.append(product)
db.session.commit()

# Voir tous les favoris d'un user
user.favorites  # ← Liste de Products

# Voir qui a favorisé un product
product.favorited_by  # ← Liste d'Users

# Supprimer un favori
user.favorites.remove(product)
db.session.commit()
```

---

## 2️⃣ Déploiement en Production

### Problème : Migrations et downtime

En production, si vous avez des millions de lignes :

```python
# ❌ DANGEREUX : Bloque la table pendant 30 secondes
op.add_column('product', sa.Column('new_column', sa.String(100)))
```

**Qu'est-ce qui se passe :**
- PostgreSQL verrouille la table
- Les INSERT/UPDATE/SELECT attendent
- Downtime = Perte d'argent

### Solution 1 : Zero-downtime migrations

**Pattern :** Ajouter la colonne en arrière-plan

```python
def upgrade() -> None:
    # Ajouter avec default pour ne pas bloquer
    op.add_column('product', 
        sa.Column('new_column', sa.String(100), 
                  nullable=True,  # Important !
                  server_default=None))
```

**Avantages :**
- ✅ Ne verrouille pas
- ✅ Les reads/writes continuent
- ✅ Zéro downtime

### Solution 2 : Blue/Green deployment

```
Production actuelle (BLUE) :
├── Old code
├── Old schema
└── Old database

Production nouvelle (GREEN) :
├── New code
├── New schema
└── New database (migré)

Migration :
1. GREEN déploiement en parallèle
2. Load balancer : 10% → GREEN
3. Si OK : 50% → GREEN
4. Si OK : 100% → GREEN
5. Arrêter BLUE
```

**Avantages :**
- ✅ Rollback instant si erreur
- ✅ Test réel en production
- ✅ Zéro perte de données

### Solution 3 : Feature flags

```python
# Code
if is_feature_enabled('new_product_column'):
    # Utiliser new_column
else:
    # Utiliser old_schema

# Workflow
1. Déployer code (avec feature = OFF)
2. Exécuter migration
3. Activer feature = ON
4. Monitorer les erreurs
5. Si OK : supprimer ancien code
```

---

## 3️⃣ Cas Réels Complexes

### Cas 1 : Ajouter une colonne sans downtime (millions de lignes)

**Problème :** `ALTER TABLE users ADD COLUMN email VARCHAR(100) NOT NULL` bloque pendant minutes.

**Solution :**

```python
# Migration 1 : Ajouter nullable
def upgrade() -> None:
    op.add_column('users', sa.Column('email', sa.String(100), nullable=True))

def downgrade() -> None:
    op.drop_column('users', 'email')

# En arrière-plan (dans l'app) :
# UPDATE users SET email = CONCAT('user_', id, '@example.com')
# WHERE email IS NULL

# Migration 2 : Ajouter NOT NULL (après que les données soient remplies)
def upgrade() -> None:
    op.alter_column('users', 'email', nullable=False)

def downgrade() -> None:
    op.alter_column('users', 'email', nullable=True)
```

### Cas 2 : Renommer une colonne avec Foreign Keys

**Problème :** Vous voulez renommer `product_type_id` en `type_id`

```python
# ❌ MAUVAIS : Les FK cassent
op.alter_column('product', 'product_type_id', new_column_name='type_id')

# ✅ BON : Gérer les dépendances
def upgrade() -> None:
    # 1. Créer la nouvelle colonne
    op.add_column('product', sa.Column('type_id', sa.Integer(), nullable=True))
    
    # 2. Copier les données
    op.execute('UPDATE product SET type_id = product_type_id')
    
    # 3. Copier la FK
    op.drop_constraint('fk_product_type_id', 'product', type_='foreignkey')
    op.create_foreign_key('fk_type_id', 'product', 'product_type', 
                          ['type_id'], ['id'])
    
    # 4. Supprimer l'ancienne colonne
    op.drop_column('product', 'product_type_id')
```

### Cas 3 : Changer un type sur millions de lignes

**Problème :** Changer `price : Integer` → `price : Numeric(10,2)`

```python
def upgrade() -> None:
    # PostgreSQL peut faire la conversion automatiquement
    op.alter_column('product', 'price',
        existing_type=sa.INTEGER(),
        type_=sa.Numeric(precision=10, scale=2),
        existing_nullable=False)

# En production, voici ce qui se passe en arrière-plan :
# PostgreSQL crée une nouvelle colonne temporaire
# Copie et convertit les données (INTEGER → Numeric)
# Renomme la colonne
# Tout cela PENDANT que l'app continue de lire/écrire !
```

### Cas 4 : Ajouter une contrainte UNIQUE sur colonne existante

**Problème :** Vous voulez que `username` soit UNIQUE, mais il y a des doublons

```python
def upgrade() -> None:
    # 1. Supprimer les doublons d'abord
    op.execute("""
        DELETE FROM users WHERE id NOT IN (
            SELECT MIN(id) FROM users GROUP BY username
        )
    """)
    
    # 2. Ajouter la contrainte
    op.create_unique_constraint('uq_username', 'users', ['username'])

def downgrade() -> None:
    op.drop_constraint('uq_username', 'users', type_='unique')
```

### Cas 5 : Migration avec conditions

**Problème :** Vous avez 2 bases (dev + prod) avec schémas différents

```python
def upgrade() -> None:
    # Vérifier que la colonne n'existe pas déjà
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    
    columns = [col['name'] for col in inspector.get_columns('product')]
    
    if 'sku' not in columns:
        op.add_column('product', sa.Column('sku', sa.String(50)))

def downgrade() -> None:
    # Vérifier avant de supprimer
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    
    columns = [col['name'] for col in inspector.get_columns('product')]
    
    if 'sku' in columns:
        op.drop_column('product', 'sku')
```

---

## 4️⃣ Performance & Optimization

### Indices : Quand et comment

```python
# ✅ AJOUTER un index si :

# 1. Colonne utilisée dans WHERE
op.create_index('ix_product_category', 'product', ['category'])

# 2. Colonne utilisée dans JOIN (FK)
op.create_index('ix_product_type_id', 'product', ['product_type_id'])

# 3. Colonne utilisée en ORDER BY sur grosse table
op.create_index('ix_product_created_at', 'product', ['created_at'])

# ❌ NE PAS ajouter d'index si :
# - Table < 1000 lignes (index plus lent que table scan)
# - Colonne change souvent (index maintenance overhead)
# - Peu de valeurs uniques (pas de sélectivité)
```

### Index composite

```python
# Recherche fréquente : WHERE category = 'X' AND price > 100
op.create_index('ix_category_price', 'product', 
               ['category', 'price'])

# ✅ Efficace pour : WHERE category=X AND price>Y
# ❌ Inefficace pour : WHERE price > Y (ne commence pas par category)
```

### Indexes partiels

```python
# Optimisation : Indexer seulement les produits actifs
op.execute("""
    CREATE INDEX ix_active_products 
    ON product(id) 
    WHERE status = 'active'
""")

# ✅ Index beaucoup plus petit
# ✅ Plus rapide à mettre à jour
```

### Monitoring des performances

```sql
-- Voir les index inutilisés
SELECT * FROM pg_stat_user_indexes 
WHERE idx_scan = 0;

-- Voir les requêtes lentes
SELECT query, mean_time, calls 
FROM pg_stat_statements 
WHERE mean_time > 1000 
ORDER BY mean_time DESC;

-- Taille des tables
SELECT relname, pg_size_pretty(pg_total_relation_size(relid))
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(relid) DESC;
```

---

## 5️⃣ Stratégies de Migration

### Stratégie 1 : Migrations par release

```
Release 1.0 :
├── Migration : Create tables
└── Code : Schema v1

Release 1.1 :
├── Migration : Add email column
└── Code : Schema v1.1

Release 1.2 :
├── Migration : Make email unique
└── Code : Schema v1.2
```

**Avantages :**
- ✅ Clair et traçable
- ✅ Facile de rollback par release

### Stratégie 2 : Migrations par fonction

```
Feature: "User authentication"
├── Migration 1 : Create users table
├── Migration 2 : Add password_hash
├── Migration 3 : Add email_verified
└── Feature flag : Authentication = OFF
```

**Avantages :**
- ✅ Feature complète isolée
- ✅ Facile de déployer/rétracter feature

### Stratégie 3 : Migrations idempotentes

```python
# ✅ BON : Migration idempotente
def upgrade() -> None:
    # Ne fera rien si la table existe déjà
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    
    if 'users' not in inspector.get_table_names():
        op.create_table(...)
```

**Avantages :**
- ✅ Peut être exécutée multiple fois
- ✅ Utile pour seed/replay

### Stratégie 4 : Migrations avec données

```python
# Seed données par environnement
def upgrade() -> None:
    if os.getenv('ENV') == 'production':
        # Rien en production
        pass
    else:
        # Ajouter données de test
        op.execute("""
            INSERT INTO product_type (name) VALUES
            ('Test Category')
        """)
```

---

## 📊 Comparaison : Simple vs Complex migrations

```
SIMPLE (STEP1-5) :
├── Autogenerate fonctionne
├── Pas de données existantes
├── Pas de dépendances complexes
└── ✅ Facile : 5 minutes

COMPLEX (Cas réels) :
├── Édition manuelle souvent nécessaire
├── Millions de lignes existantes
├── Dépendances (FK, constraints, indexes)
├── Performance critique
├── Zéro downtime requis
└── ⚠️ Difficile : 2-3 heures de planning
```

---

## 🎯 Check-list : Avant de migrer en production

```
Avant la migration :
□ Backup complet de la BD
□ Plan de rollback documenté
□ Test sur environnement staging
□ Monitoring configuré
□ Notifier les équipes
□ Fenêtre de maintenance réservée (si possible)

Pendant la migration :
□ Monitorer les performances
□ Vérifier les logs
□ Avoir un rollback prêt

Après la migration :
□ Vérifier l'intégrité des données
□ Vérifier les performances
□ Mettre à jour la documentation
□ Nettoyer les versions anciennes
```

---

## 📚 Ressources avancées

- **PostgreSQL Performance Tuning** : https://wiki.postgresql.org/wiki/Performance_Optimization
- **Alembic Advanced** : https://alembic.sqlalchemy.org/en/latest/index.html
- **Database Refactoring** : https://martinfowler.com/bliki/DatabaseRefactoring.html

---

## 🎓 Résumé

Vous savez maintenant :

✅ Many-to-Many relationships  
✅ Zéro-downtime migrations  
✅ Blue/Green deployment  
✅ Gérer les cas complexes (FK, contraintes, types)  
✅ Performance et indexation  
✅ Stratégies de migration en production  

**Vous êtes maintenant une référence Alembic ! 🚀**
