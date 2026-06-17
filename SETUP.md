# SETUP - Explication détaillée

## **RÉSUMÉ DES ÉTAPES 1-5**

### **ÉTAPE 1 : Environnement Virtuel**
```powershell
python -m venv venv
.\venv\Scripts\Activate
```
**Pourquoi ?** Python a besoin d'un environnement **isolé**. Chaque projet Python peut avoir des versions différentes des mêmes bibliothèques. Le `venv` crée une "sandbox" pour ce projet uniquement.

---

### **ÉTAPE 2 : Installer les dépendances**
```powershell
pip install sqlalchemy alembic psycopg2-binary
```
**Pourquoi ?**
- `sqlalchemy` = Bibliothèque pour gérer les bases de données en Python (ORM)
- `alembic` = Outil pour créer et appliquer les migrations (versions de votre BD)
- `psycopg2-binary` = Driver pour connecter Python à PostgreSQL

---

### **ÉTAPE 3 : Initialiser Alembic**
```powershell
alembic init alembic
```
**Pourquoi ?** Alembic crée une structure de dossiers et fichiers pour gérer vos migrations. C'est la base du système de versioning.

---

### **ÉTAPE 4 : config.py**
```python
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/ecommerce"
```
**Pourquoi ?** On dit à Python comment se connecter à PostgreSQL (adresse, login, mot de passe, nom BD).

---

### **ÉTAPE 5 : alembic.ini**
```ini
sqlalchemy.url = postgresql://postgres:postgres@localhost:5432/ecommerce
```
**Pourquoi ?** On dit à Alembic comment se connecter à la BD (même info que config.py).

---

## **Le Workflow global :**

```
Votre code Python (models.py)
        ↓
    Alembic (génère les migrations)
        ↓
    PostgreSQL (reçoit les tables)
```

Vous créez les modèles Python → Alembic crée automatiquement les fichiers SQL → PostgreSQL exécute.
