# 🚀 GUIDE DE DÉMARRAGE - E-COMMERCE DÉLICE'GO

## ✅ Ce qui existe DÉJÀ dans le projet

### Base de données
- ✅ `orders` - Commandes internes (POS, laboratoire)
- ✅ `order_items` - Détails commandes internes
- ✅ `delivery_slots` - Créneaux de livraison
- ✅ `stock_movements` - Mouvements de stock
- ✅ `customers` - Base clients
- ✅ `menu_items` - Catalogue produits
- ✅ `stores` - Points de vente
- ✅ Prévisions ML opérationnelles

### Backend (FastAPI)
- ✅ API REST avec authentification JWT
- ✅ Modèles SQLAlchemy complets
- ✅ Pipeline ML (prévisions, training)
- ✅ Tests automatisés (88 tests)

### Manque pour l'e-commerce client
- ❌ API publique commande en ligne
- ❌ Système de paiement (Stripe/PayPal)
- ❌ Frontend client (interface web)
- ❌ Gestion panier temps réel
- ❌ Notifications commandes
- ❌ Déduction stocks automatique à la vente

---

## 🎯 PLAN D'ACTION SIMPLIFIÉ (MVP)

### Étape 1 : API Backend E-commerce (2-3 jours)
**Objectif** : Créer les endpoints nécessaires pour la commande en ligne

#### Fichiers à créer :

```
backend/
├── routes/
│   └── ecommerce.py          # Routes publiques e-commerce
├── services/
│   ├── cart_service.py        # Gestion panier
│   ├── order_service.py       # Création commandes
│   ├── payment_service.py     # Intégration Stripe
│   └── stock_service.py       # Déduction stocks
└── schemas/
    ├── cart.py                # Schémas Pydantic panier
    ├── order_public.py        # Schémas commandes publiques
    └── payment.py             # Schémas paiement
```

#### Endpoints à développer :

```python
# Catalogue produits
GET  /api/public/products              # Liste produits disponibles
GET  /api/public/products/{id}         # Détail produit

# Panier
POST   /api/public/cart                # Créer/mettre à jour panier
GET    /api/public/cart/{session_id}   # Récupérer panier
DELETE /api/public/cart/{session_id}   # Vider panier

# Créneaux livraison
GET /api/public/delivery-slots         # Créneaux disponibles

# Commande
POST /api/public/orders                # Créer commande
GET  /api/public/orders/{order_number} # Suivi commande

# Paiement
POST /api/public/payment/intent        # Créer intention paiement Stripe
POST /api/public/payment/confirm       # Confirmer paiement
POST /api/webhooks/stripe              # Webhook Stripe
```

---

### Étape 2 : Frontend Client (3-4 jours)
**Objectif** : Interface web pour les clients

#### Structure Next.js :

```
frontend-client/
├── app/
│   ├── page.tsx                   # Page d'accueil
│   ├── products/
│   │   ├── page.tsx               # Catalogue produits
│   │   └── [id]/page.tsx          # Détail produit
│   ├── cart/
│   │   └── page.tsx               # Panier
│   ├── checkout/
│   │   ├── page.tsx               # Informations livraison
│   │   └── payment/page.tsx       # Paiement
│   └── order/
│       └── [orderNumber]/page.tsx # Confirmation + suivi
├── components/
│   ├── ProductCard.tsx
│   ├── CartItem.tsx
│   ├── CheckoutForm.tsx
│   └── PaymentForm.tsx
└── lib/
    ├── api.ts                     # Client API
    └── stripe.ts                  # Configuration Stripe
```

---

### Étape 3 : Intégration Paiement (1-2 jours)
**Objectif** : Paiements sécurisés avec Stripe

#### Configuration nécessaire :

1. **Créer compte Stripe** : https://stripe.com
2. **Obtenir clés API** : Test + Production
3. **Configurer webhook** : Pour confirmation paiement

#### Variables d'environnement (.env) :

```bash
# Stripe
STRIPE_SECRET_KEY=sk_test_xxxxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_STRIPE_KEY=pk_test_xxxxx
```

---

## 📝 CODE À DÉVELOPPER - EXEMPLE SERVICE COMMANDE

### `backend/services/order_service.py`

```python
from typing import List, Dict
from sqlalchemy.orm import Session
from backend.models import Order, OrderItem, StockMovement, MenuItem
from backend.services.stock_service import StockService

class OrderService:
    """Service de gestion des commandes e-commerce"""
    
    def __init__(self, db: Session):
        self.db = db
        self.stock_service = StockService(db)
    
    async def create_order(
        self,
        customer_email: str,
        customer_name: str,
        items: List[Dict],  # [{"menu_item_id": 1, "quantity": 2}, ...]
        delivery_data: Dict,
        delivery_slot_id: int
    ) -> Order:
        """
        Crée une commande e-commerce
        
        1. Vérifie disponibilité stocks
        2. Crée la commande
        3. Réserve les stocks
        4. Retourne l'objet Order
        """
        
        # 1. Vérifier disponibilité
        for item in items:
            available = self.stock_service.check_availability(
                item["menu_item_id"],
                item["quantity"]
            )
            if not available:
                raise ValueError(f"Stock insuffisant pour item {item['menu_item_id']}")
        
        # 2. Créer commande
        order = Order(
            order_number=self._generate_order_number(),
            customer_email=customer_email,
            customer_name=customer_name,
            delivery_address=delivery_data["address"],
            delivery_city=delivery_data["city"],
            delivery_postal_code=delivery_data["postal_code"],
            delivery_slot_id=delivery_slot_id,
            status="pending",
            payment_status="pending"
        )
        
        # 3. Ajouter items
        total = 0
        for item_data in items:
            menu_item = self.db.query(MenuItem).get(item_data["menu_item_id"])
            unit_price = menu_item.price
            quantity = item_data["quantity"]
            
            order_item = OrderItem(
                menu_item_id=menu_item.menu_item_id,
                quantity=quantity,
                unit_price=unit_price,
                total_price=unit_price * quantity
            )
            order.items.append(order_item)
            total += order_item.total_price
        
        # 4. Calculer totaux
        order.subtotal = total
        order.tax_amount = total * 0.20  # TVA 20%
        order.delivery_fee = 5.00
        order.total_amount = order.subtotal + order.tax_amount + order.delivery_fee
        
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        
        return order
    
    async def confirm_payment(self, order_id: int, payment_intent_id: str):
        """Confirme le paiement et déduit les stocks"""
        order = self.db.query(Order).get(order_id)
        
        # Marquer comme payé
        order.mark_as_paid(payment_intent_id, "card")
        
        # Déduire les stocks
        for item in order.items:
            self.stock_service.deduct_stock(
                menu_item_id=item.menu_item_id,
                quantity=item.quantity,
                order_id=order.id,
                reason=f"Commande e-commerce {order.order_number}"
            )
        
        self.db.commit()
        return order
    
    def _generate_order_number(self) -> str:
        """Génère un numéro de commande unique"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"ORD-{timestamp}"
```

---

## 🎨 EXEMPLE INTERFACE CLIENT

### Page produits (Next.js + TailwindCSS)

```tsx
// app/products/page.tsx
import { ProductCard } from '@/components/ProductCard';

async function getProducts() {
  const res = await fetch('http://localhost:8000/api/public/products');
  return res.json();
}

export default async function ProductsPage() {
  const products = await getProducts();
  
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Notre Carte</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {products.map((product) => (
          <ProductCard key={product.id} product={product} />
        ))}
      </div>
    </div>
  );
}
```

```tsx
// components/ProductCard.tsx
'use client';

import { useState } from 'react';
import { useCart } from '@/lib/cart-context';

export function ProductCard({ product }) {
  const { addItem } = useCart();
  const [quantity, setQuantity] = useState(1);
  
  const handleAddToCart = () => {
    addItem({
      menu_item_id: product.id,
      name: product.name,
      price: product.price,
      quantity
    });
  };
  
  return (
    <div className="border rounded-lg p-4 shadow-sm hover:shadow-md transition">
      <img 
        src={product.image_url || '/placeholder.jpg'} 
        alt={product.name}
        className="w-full h-48 object-cover rounded mb-4"
      />
      
      <h3 className="text-xl font-semibold">{product.name}</h3>
      <p className="text-gray-600 mb-4">{product.description}</p>
      
      <div className="flex items-center justify-between">
        <span className="text-2xl font-bold">{product.price}€</span>
        
        <div className="flex items-center gap-2">
          <input
            type="number"
            min="1"
            value={quantity}
            onChange={(e) => setQuantity(parseInt(e.target.value))}
            className="w-16 border rounded px-2 py-1"
          />
          <button
            onClick={handleAddToCart}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          >
            Ajouter
          </button>
        </div>
      </div>
    </div>
  );
}
```

---

## ⚡ DÉMARRAGE RAPIDE

### 1. Backend API

```bash
# Créer les nouveaux endpoints
cd backend

# Créer le fichier routes/ecommerce.py
touch routes/ecommerce.py

# Créer les services
mkdir -p services
touch services/order_service.py
touch services/cart_service.py
touch services/payment_service.py
touch services/stock_service.py

# Installer Stripe
pip install stripe

# Lancer le serveur
uvicorn main:app --reload --port 8000
```

### 2. Frontend Client

```bash
# Créer le projet Next.js
npx create-next-app@latest frontend-client
cd frontend-client

# Installer dépendances
npm install @stripe/stripe-js @stripe/react-stripe-js
npm install axios zustand

# Lancer en dev
npm run dev
```

---

## 🎯 PROCHAINES ACTIONS CONCRÈTES

**Voulez-vous que je vous aide à :**

1. ✅ **Créer les endpoints API backend** (routes/ecommerce.py) ?
2. ✅ **Développer le service de gestion commandes** (order_service.py) ?
3. ✅ **Intégrer Stripe** (payment_service.py) ?
4. ✅ **Setup le frontend Next.js** (structure complète) ?
5. ✅ **Créer l'interface panier** (composants React) ?

**Dites-moi par quoi commencer et je génère le code complet !** 🚀
