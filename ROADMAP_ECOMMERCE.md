# 🚀 ROADMAP : Clone Inpulse.ai + E-commerce Client
## Projet : Délice'Go Pro - Système Complet de Gestion Restaurant + ML

---

## 📋 VISION DU PROJET

### Objectif
Créer une plateforme complète qui combine :
1. **Prédictions ML** (actuel) : Prévisions de ventes, optimisation stocks
2. **E-commerce Client** (nouveau) : Commande en ligne, paiement, livraison
3. **Gestion Automatique** : Déduction stocks, préparation commandes, dispatch

### Utilisateurs Cibles
- 👨‍🍳 **Restaurant** : Gestion, prévisions, préparation
- 👤 **Clients finaux** : Commande, paiement, suivi
- 👔 **Administrateurs** : Dashboard global, analytics

---

## 🏗️ ARCHITECTURE GLOBALE

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND CLIENT                          │
│  (React/Next.js) - Interface publique e-commerce            │
│  • Catalogue produits  • Panier  • Paiement                │
│  • Choix créneaux     • Suivi commande                     │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│                 API GATEWAY (FastAPI)                        │
│  • Auth JWT  • Routes publiques  • Routes internes          │
└─────────────────┬───────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┬──────────────┐
    │             │             │              │
┌───▼────┐   ┌───▼────┐   ┌───▼────┐   ┌────▼─────┐
│ Orders │   │ Stock  │   │   ML   │   │ Payment  │
│Service │   │Manager │   │Pipeline│   │ Service  │
└────────┘   └────────┘   └────────┘   └──────────┘
    │             │             │              │
    └─────────────┴─────────────┴──────────────┘
                  │
         ┌────────▼────────┐
         │   MySQL DB      │
         │  + Redis Cache  │
         └─────────────────┘
```

---

## 📦 MODULES À DÉVELOPPER

### Phase 1 : Infrastructure & Base de données (2-3 jours)
- [ ] 1.1 Schéma DB complet (orders, order_items, delivery_slots, payments)
- [ ] 1.2 Modèles SQLAlchemy (Order, OrderItem, DeliverySlot, Payment)
- [ ] 1.3 Migrations Alembic
- [ ] 1.4 Configuration Redis pour cache
- [ ] 1.5 Setup Docker Compose complet

### Phase 2 : API Backend - Gestion Commandes (3-4 jours)
- [ ] 2.1 Endpoints catalogue produits (GET /api/public/products)
- [ ] 2.2 Gestion panier (POST/PUT/DELETE /api/cart)
- [ ] 2.3 Créneaux de livraison disponibles (GET /api/delivery-slots)
- [ ] 2.4 Création commande (POST /api/orders)
- [ ] 2.5 Validation disponibilité stock temps réel
- [ ] 2.6 Calcul prix automatique (TVA, frais livraison)

### Phase 3 : Intégration Paiement (2-3 jours)
- [ ] 3.1 Intégration Stripe/PayPal
- [ ] 3.2 Webhooks paiement
- [ ] 3.3 Gestion statuts paiement (pending, paid, failed, refunded)
- [ ] 3.4 Sécurisation transactions
- [ ] 3.5 Génération factures PDF

### Phase 4 : Gestion Stocks Automatique (2 jours)
- [ ] 4.1 Service de déduction stocks (stock_manager.py)
- [ ] 4.2 Vérification disponibilité pré-commande
- [ ] 4.3 Réservation stocks pendant paiement
- [ ] 4.4 Libération stocks si échec paiement
- [ ] 4.5 Alertes stocks bas
- [ ] 4.6 Logs mouvements de stock

### Phase 5 : Système de Préparation (2 jours)
- [ ] 5.1 Dashboard préparation cuisine
- [ ] 5.2 Impression tickets de commande
- [ ] 5.3 États commande (new, preparing, ready, delivered)
- [ ] 5.4 Notifications temps réel (WebSocket)
- [ ] 5.5 Historique préparation

### Phase 6 : Frontend Client (4-5 jours)
- [ ] 6.1 Setup Next.js + TailwindCSS
- [ ] 6.2 Page catalogue produits + filtres
- [ ] 6.3 Système panier avec persistance
- [ ] 6.4 Sélection créneau livraison
- [ ] 6.5 Formulaire paiement Stripe
- [ ] 6.6 Page confirmation + suivi commande
- [ ] 6.7 Compte client (historique, favoris)
- [ ] 6.8 Responsive mobile

### Phase 7 : Dashboard Restaurant (3 jours)
- [ ] 7.1 Vue temps réel commandes entrantes
- [ ] 7.2 Gestion créneaux de livraison
- [ ] 7.3 Statistiques ventes e-commerce
- [ ] 7.4 Intégration avec prévisions ML existantes
- [ ] 7.5 Gestion produits (CRUD)

### Phase 8 : Tests & Qualité (2-3 jours)
- [ ] 8.1 Tests unitaires nouveaux modules
- [ ] 8.2 Tests intégration paiement
- [ ] 8.3 Tests e2e Cypress/Playwright
- [ ] 8.4 Load testing (simulations)
- [ ] 8.5 Sécurité (OWASP, injections SQL)

### Phase 9 : Déploiement & Production (2 jours)
- [ ] 9.1 Setup CI/CD (GitHub Actions)
- [ ] 9.2 Configuration serveur production
- [ ] 9.3 HTTPS + domaine
- [ ] 9.4 Monitoring (Sentry, Prometheus)
- [ ] 9.5 Backups automatiques DB
- [ ] 9.6 Documentation API (Swagger)

---

## 🗃️ NOUVEAU SCHÉMA BASE DE DONNÉES

### Tables à créer

```sql
-- Commandes clients
CREATE TABLE orders (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id BIGINT UNSIGNED,
    customer_email VARCHAR(255) NOT NULL,
    customer_name VARCHAR(255) NOT NULL,
    customer_phone VARCHAR(50),
    
    -- Montants
    subtotal DECIMAL(10,2) NOT NULL,
    tax_amount DECIMAL(10,2) NOT NULL,
    delivery_fee DECIMAL(10,2) DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    
    -- Livraison
    delivery_slot_id BIGINT UNSIGNED,
    delivery_address TEXT NOT NULL,
    delivery_city VARCHAR(100),
    delivery_postal_code VARCHAR(20),
    delivery_instructions TEXT,
    
    -- États
    status ENUM('pending', 'paid', 'preparing', 'ready', 'out_for_delivery', 'delivered', 'cancelled') DEFAULT 'pending',
    payment_status ENUM('pending', 'authorized', 'paid', 'failed', 'refunded') DEFAULT 'pending',
    payment_method VARCHAR(50),
    payment_intent_id VARCHAR(255),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    paid_at TIMESTAMP NULL,
    prepared_at TIMESTAMP NULL,
    delivered_at TIMESTAMP NULL,
    
    INDEX idx_status (status),
    INDEX idx_customer_email (customer_email),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL,
    FOREIGN KEY (delivery_slot_id) REFERENCES delivery_slots(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Détails des commandes
CREATE TABLE order_items (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id BIGINT UNSIGNED NOT NULL,
    menu_item_id BIGINT UNSIGNED NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    special_instructions TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_order_id (order_id),
    INDEX idx_menu_item_id (menu_item_id),
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_item_id) REFERENCES menu_items(menu_item_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Créneaux de livraison
CREATE TABLE delivery_slots (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL,
    time_start TIME NOT NULL,
    time_end TIME NOT NULL,
    max_orders INT DEFAULT 10,
    current_orders INT DEFAULT 0,
    is_available BOOLEAN DEFAULT TRUE,
    store_id BIGINT UNSIGNED,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    UNIQUE KEY unique_slot (date, time_start, store_id),
    INDEX idx_date (date),
    INDEX idx_available (is_available),
    FOREIGN KEY (store_id) REFERENCES stores(store_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Mouvements de stock (pour traçabilité)
CREATE TABLE stock_movements (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    menu_item_id BIGINT UNSIGNED NOT NULL,
    store_id BIGINT UNSIGNED NOT NULL,
    order_id BIGINT UNSIGNED,
    movement_type ENUM('order', 'restock', 'adjustment', 'waste') NOT NULL,
    quantity_change INT NOT NULL, -- négatif pour sortie, positif pour entrée
    previous_quantity INT,
    new_quantity INT,
    reason TEXT,
    user_id BIGINT UNSIGNED,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_menu_item (menu_item_id),
    INDEX idx_order_id (order_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (menu_item_id) REFERENCES menu_items(menu_item_id) ON DELETE CASCADE,
    FOREIGN KEY (store_id) REFERENCES stores(store_id) ON DELETE CASCADE,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Panier temporaire (optionnel, peut être en Redis)
CREATE TABLE carts (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    customer_id BIGINT UNSIGNED,
    items JSON NOT NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    
    INDEX idx_session (session_id),
    INDEX idx_customer (customer_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## 🛠️ STACK TECHNIQUE

### Backend
- **FastAPI** (existant) : API REST
- **SQLAlchemy** : ORM
- **Alembic** : Migrations DB
- **Redis** : Cache + sessions
- **Celery** : Tâches async (emails, notifications)
- **Stripe API** : Paiements
- **WebSocket** : Notifications temps réel

### Frontend
- **Next.js 14** : React framework (SSR/SSG)
- **TailwindCSS** : Styling
- **Zustand** : State management
- **React Query** : Data fetching
- **Stripe Elements** : Formulaire paiement
- **Socket.io-client** : WebSocket

### DevOps
- **Docker Compose** : Orchestration
- **Nginx** : Reverse proxy
- **GitHub Actions** : CI/CD
- **Sentry** : Error tracking

---

## 💰 BUDGET ESTIMÉ (si développement externe)

- **Phase 1-2** : 15-20h → 1 500-2 000€
- **Phase 3** : 10-15h → 1 000-1 500€
- **Phase 4-5** : 10-12h → 1 000-1 200€
- **Phase 6** : 25-30h → 2 500-3 000€
- **Phase 7-9** : 15-20h → 1 500-2 000€

**Total estimé** : 7 500-9 700€ (80-100h de dev)

---

## ⏱️ TIMELINE RÉALISTE

- **Version MVP** (commande + paiement basique) : 3-4 semaines
- **Version complète** : 6-8 semaines
- **Production-ready** : 8-10 semaines

---

## 🎯 PROCHAINES ÉTAPES IMMÉDIATES

1. ✅ **Valider le périmètre fonctionnel** (quelles features exactement ?)
2. 📝 **Créer les modèles de données** (tables SQL)
3. 🔧 **Développer l'API backend** (endpoints commandes)
4. 💳 **Intégrer Stripe** (paiements)
5. 🎨 **Créer le frontend client** (interface e-commerce)
6. 🧪 **Tester l'ensemble** (e2e)
7. 🚀 **Déployer en production**

---

## 📞 BESOIN D'AIDE POUR COMMENCER ?

Je peux vous aider avec :
1. Création du schéma DB complet
2. Développement des modèles SQLAlchemy
3. Création des endpoints API
4. Setup du frontend Next.js
5. Intégration paiement Stripe
6. Tests et déploiement

**Dites-moi par quelle phase vous voulez commencer !** 🚀
