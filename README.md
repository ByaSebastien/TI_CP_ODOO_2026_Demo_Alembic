# 🎓 Alembic + SQLAlchemy + PostgreSQL Course Project

Un projet pédagogique complet pour maîtriser **les migrations de base de données** avec Alembic et SQLAlchemy.

---

## 🚀 Quick Start

### Prérequis
- Python 3.8+
- PostgreSQL installé et en cours d'exécution
- Git

### Installation
```bash
# 1. Cloner le projet
git clone <repo-url>
cd TestAlembicAlchemy

# 2. Créer l'environnement virtuel
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell

# 3. Installer les dépendances
pip install sqlalchemy alembic psycopg2-binary

# 4. Créer la base de données PostgreSQL
psql -U postgres
postgres=# CREATE DATABASE ecommerce;

# 5. Appliquer les migrations
alembic upgrade head

# ✅ Vous êtes prêt !
```

---

## 📚 Structure du cours

Ce projet est organisé en **6 STEPs** progressifs :

```mermaid
graph LR
    A["SETUP<br/>Initialisation"] --> B["STEP1<br/>ProductType + Product"]
    B --> C["STEP2<br/>Stock + Erreur"]
    C --> D["STEP3<br/>Add/Remove colonne"]
    D --> E["STEP4<br/>Corriger données"]
    E --> F["STEP5<br/>Migrations complexes"]
    
    style A fill:#1976d2,stroke:#0d47a1,color:#fff
    style B fill:#388e3c,stroke:#1b5e20,color:#fff
    style C fill:#f57c00,stroke:#e65100,color:#fff
    style D fill:#c2185b,stroke:#880e4f,color:#fff
    style E fill:#7b1fa2,stroke:#4a148c,color:#fff
    style F fill:#fbc02d,stroke:#f57f17,color:#000
```

| Fichier | Sujet | Durée |
|---------|-------|-------|
| **SETUP.md** | Configuration initiale (venv, DB, Alembic) | 10 min |
| **STEP1.md** | Créer ProductType + Product avec CRUD | 15 min |
| **STEP2.md** | Stock + One-to-One + Erreur + Rollback | 20 min |
| **STEP3.md** | Ajouter puis supprimer une colonne | 10 min |
| **STEP4.md** | Corriger des données via UPDATE | 10 min |
| **STEP5.md** | Migrations complexes (Rename, ALTER, INDEX) | 15 min |

**Total : ~80 minutes** de cours pratique

---

## 📊 Architecture du projet

```
TestAlembicAlchemy/
├── 📁 app/                          # Application principale
│   ├── __init__.py
│   └── 📁 models/                   # Modèles SQLAlchemy
│       ├── __init__.py
│       ├── product_type.py          # ProductType (catégories)
│       ├── product.py               # Product (articles)
│       └── stock.py                 # Stock (inventaire)
│
├── 📁 alembic/                      # Migrations Alembic
│   ├── env.py                       # Configuration
│   ├── alembic.ini                 # Paramètres BD
│   └── 📁 versions/                 # 10 migrations appliquées
│
├── config.py                        # Configuration DB
├── main.py                          # Tests et exemples
│
├── 📋 Documentation
│   ├── README.md                    # Ce fichier
│   ├── SETUP.md                     # Étape 0
│   ├── STEP1.md → STEP5.md          # Étapes 1-5
│   └── CHEAT_SHEET.md              # Référence rapide
│
└── .gitignore                       # Fichiers ignorés
```

---

## 🔄 Diagramme des Relationships

### Modèles et leurs relations

```mermaid
erDiagram
    PRODUCT_TYPE ||--o{ PRODUCT : has
    PRODUCT ||--|| STOCK : has

    PRODUCT_TYPE {
        int id PK
        string name UK
        string description
    }

    PRODUCT {
        int id PK
        int product_type_id FK
        string name
        string description
        float price
        datetime created_at
    }

    STOCK {
        int id PK
        int product_id FK "UNIQUE"
        numeric quantity
        string location
        int critical_level
        datetime last_updated
    }
```

### Explications

- **One-to-Many** : Un ProductType → plusieurs Products
- **One-to-One** : Un Product → exactement un Stock
- **Unique FK** : Chaque Product n'a qu'un seul Stock

---

## 🎯 Ce que vous allez apprendre

### Concepts Alembic
- ✅ Initialiser Alembic
- ✅ Générer des migrations (`--autogenerate`)
- ✅ Appliquer et annuler les migrations (`upgrade`/`downgrade`)
- ✅ Migrations manuelles pour les données

### Opérations BD
- ✅ Créer/supprimer des tables
- ✅ Ajouter/supprimer/renommer des colonnes
- ✅ Changer des types de colonne
- ✅ Ajouter des INDEX
- ✅ Gérer les contraintes

### Cas réalistes
- ✅ Gérer les erreurs (`NOT NULL violation`)
- ✅ Rollback et correction
- ✅ Corriger les données via migration
- ✅ Évolutivité du schéma en production

---

## 🔥 Démonstration : Évolution du schéma

```mermaid
graph LR
    A["Migration 1<br/>CREATE tables"] --> B["Migration 2<br/>ADD Stock"]
    B --> C["Migration 3<br/>SEED données"]
    C --> D["Migration 4<br/>ADD critical_level"]
    D --> E["Migration 5-6<br/>ADD/REMOVE colonne"]
    E --> F["Migration 7<br/>UPDATE données"]
    F --> G["Migration 8-10<br/>Rename, ALTER, INDEX"]
    
    style A fill:#2e7d32,stroke:#1b5e20,color:#fff
    style B fill:#2e7d32,stroke:#1b5e20,color:#fff
    style C fill:#e8790c,stroke:#e65100,color:#fff
    style D fill:#e8790c,stroke:#e65100,color:#fff
    style E fill:#1565c0,stroke:#0d47a1,color:#fff
    style F fill:#1565c0,stroke:#0d47a1,color:#fff
    style G fill:#6a1b9a,stroke:#4a148c,color:#fff
```

---

## 📖 Comment utiliser ce projet

### Pendant le cours
```bash
# Dans chaque STEP, exécutez les commandes pas à pas
# Ex: STEP1.md

# 1. Créer le modèle (modifiez le fichier)
# 2. Générer la migration
alembic revision --autogenerate -m "..."

# 3. Appliquer
alembic upgrade head

# 4. Vérifier les données
# psql -U postgres ecommerce
# SELECT * FROM product;
```

### Après le cours
```bash
# Utilisez CHEAT_SHEET.md comme référence rapide
# Reproduisez les patterns sur d'autres projets

# Exemple : Ajouter une colonne
# 1. Modifier app/models/
# 2. alembic revision --autogenerate
# 3. alembic upgrade head
# Done !
```

---

## 🛠️ Commandes essentielles

```bash
# Voir l'état des migrations
alembic current

# Voir l'historique complet
alembic history --verbose

# Appliquer une migration spécifique
alembic upgrade 837196c04b60

# Revenir en arrière
alembic downgrade -1

# Vérifier les données (PostgreSQL)
psql -U postgres ecommerce
```

---

## 📋 Contenu pédagogique

### SETUP.md (15 min)
- Configuration de l'environnement
- Création de la BD PostgreSQL
- Initialisation d'Alembic

### STEP1.md (15 min)
- Créer les modèles ProductType et Product
- One-to-Many relationship
- CRUD repository pattern

### STEP2.md (20 min)
- Créer le modèle Stock
- One-to-One relationship
- Démonstration d'erreur intentionnelle
- Rollback et correction

### STEP3.md (10 min)
- Ajouter une colonne
- Réaliser que c'était une mauvaise idée
- Supprimer la colonne proprement

### STEP4.md (10 min)
- Découvrir que les données seed sont incorrectes
- Créer une migration pour les corriger
- UPDATE statements

### STEP5.md (15 min)
- Renommer une colonne
- Changer un type (Integer → Numeric)
- Ajouter un INDEX

### CHEAT_SHEET.md (Référence)
- Toutes les commandes Alembic
- Tous les patterns SQL
- Erreurs courantes + solutions
- Best practices

---

## 🎓 Concepts clés

### Relationships

```python
# One-to-Many
class ProductType:
    products = relationship("Product", back_populates="product_type")

class Product:
    product_type = relationship("ProductType", back_populates="products")

# One-to-One
class Stock:
    product = relationship("Product", back_populates="stock", uselist=False)

class Product:
    stock = relationship("Stock", back_populates="product", uselist=False)
```

### Migrations

```bash
# Schéma change → Générer migration
alembic revision --autogenerate

# Données doivent être corrigées → Migration manuelle
alembic revision

# Appliquer
alembic upgrade head

# Tester downgrade
alembic downgrade -1
```

---

## ⚡ Exemple rapide : Ajouter une colonne

**1. Modèle** (`app/models/stock.py`)
```python
email = Column(String(100))
```

**2. Générer**
```bash
alembic revision --autogenerate -m "Add email column"
```

**3. Appliquer**
```bash
alembic upgrade head
```

**✅ Fait !**

---

## 🐛 Troubleshooting

### "Database does not exist"
```bash
psql -U postgres
postgres=# CREATE DATABASE ecommerce;
```

### "Import not found"
```bash
# Vérifier que l'interpréteur Python utilise le venv
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### "Migration already applied"
```bash
alembic stamp <revision>
alembic upgrade head
```

### "Column contains NULL values"
```python
# Ajouter server_default='0' à la migration
op.add_column('table', sa.Column('col', sa.Integer(), 
              nullable=False, server_default='0'))
```

---

## 📞 Support

- 📚 **Alembic Docs** : https://alembic.sqlalchemy.org/
- 🐘 **PostgreSQL Docs** : https://www.postgresql.org/docs/
- 🐍 **SQLAlchemy Docs** : https://docs.sqlalchemy.org/

---

## 📈 Progression

```mermaid
graph LR
    A["Débutant<br/>SETUP + STEP1"] --> B["Intermédiaire<br/>STEP2 + STEP3"]
    B --> C["Confirmé<br/>STEP4 + STEP5"]
    C --> D["Expert<br/>Production Ready ✓"]
    
    style A fill:#4caf50,stroke:#2e7d32,color:#fff
    style B fill:#f57c00,stroke:#e65100,color:#fff
    style C fill:#c2185b,stroke:#880e4f,color:#fff
    style D fill:#6a1b9a,stroke:#4a148c,color:#fff
```

---

## 🎉 Résumé

À la fin de ce cours, vous serez capable de :

✅ Créer et gérer des migrations Alembic  
✅ Définir des relationships complexes  
✅ Gérer les erreurs en production  
✅ Corriger les données via migrations  
✅ Optimiser le schéma (INDEX, types)  
✅ Appliquer les best practices  

**Prêt ? Commencez par [SETUP.md](SETUP.md) ! 🚀**

---

**Made with ❤️ for learning Alembic + SQLAlchemy + PostgreSQL**
