import os
from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
from sqlalchemy import func, text
from db import SessionLocal, engine
from models import Base, Order, Inventory, Sale, Ingredient, ForecastSale, SupplierItem, Recipe
from predict_sales import predict_sales
from dotenv import load_dotenv
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# ⚡ Import PDF builder
from generate_pdf import build_pdf

# Chargement env & init DB
load_dotenv()
Base.metadata.create_all(bind=engine)

app = Flask(__name__)
CORS(app)

def get_db():
    """Gestion du cycle de vie DB"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------- Dashboard --------
@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():
    db = next(get_db())
    try:
        granularity = request.args.get("granularity", "day")
        start_date = request.args.get("start_date")
        end_date = request.args.get("end_date")

        q = db.query(Sale)
        if start_date:
            try:
                q = q.filter(Sale.order_date >= datetime.fromisoformat(start_date))
            except ValueError:
                return jsonify({"error": "Format start_date invalide"}), 400
        if end_date:
            try:
                q = q.filter(Sale.order_date <= datetime.fromisoformat(end_date))
            except ValueError:
                return jsonify({"error": "Format end_date invalide"}), 400

        total_sales = q.with_entities(func.sum(Sale.total)).scalar() or 0
        total_orders = q.with_entities(func.count(Sale.id)).scalar() or 0
        gross_margin = 0.62  # ⚠️ à remplacer par calcul réel

        top_products = (
            q.with_entities(Sale.menu_item, func.sum(Sale.quantity).label("qty"))
            .group_by(Sale.menu_item)
            .order_by(func.sum(Sale.quantity).desc())
            .limit(5).all()
        )

        if granularity == "day":
            period_expr = func.date(Sale.order_date)
        elif granularity == "week":
            period_expr = func.concat(func.year(Sale.order_date), "-W", func.week(Sale.order_date))
        elif granularity == "month":
            period_expr = func.date_format(Sale.order_date, "%Y-%m")
        else:
            return jsonify({"error": "Granularity invalide (day|week|month)"}), 400

        sales_trend = (
            q.with_entities(period_expr.label("period"), func.sum(Sale.total).label("revenue"))
            .group_by(period_expr).order_by(period_expr).all()
        )

        return jsonify({
            "granularity": granularity,
            "total_sales": float(total_sales),
            "total_orders": int(total_orders),
            "gross_margin": gross_margin,
            "top_products": [{"name": n, "quantity": int(qty)} for n, qty in top_products],
            "sales_trend": [{"date": str(p), "revenue": float(r)} for p, r in sales_trend],
        })
    finally:
        db.close()

# -------- Forecast --------
@app.route("/api/forecast", methods=["GET"])
def api_forecast():
    days = int(request.args.get("days", 7))
    preds = predict_sales(days)
    return jsonify({"period": f"{days} jours", "predictions": preds})

# -------- Orders CRUD --------
@app.route("/api/orders", methods=["GET"])
def get_orders():
    db = next(get_db())
    try:
        rows = db.query(Order).all()
        return jsonify([{"id": o.id, "name": o.name, "status": o.status} for o in rows])
    finally:
        db.close()

@app.route("/api/orders", methods=["POST"])
def create_order():
    db = next(get_db())
    try:
        data = request.json
        o = Order(name=data["name"], status=data.get("status", "en attente"))
        db.add(o)
        db.commit()
        db.refresh(o)
        return jsonify({"id": o.id, "name": o.name, "status": o.status}), 201
    finally:
        db.close()

@app.route("/api/orders/<int:oid>", methods=["PUT"])
def update_order(oid):
    db = next(get_db())
    try:
        o = db.query(Order).filter(Order.id == oid).first()
        if not o:
            return jsonify({"error": "Commande non trouvée"}), 404
        data = request.json
        o.name = data.get("name", o.name)
        o.status = data.get("status", o.status)
        db.commit()
        return jsonify({"id": o.id, "name": o.name, "status": o.status})
    finally:
        db.close()

@app.route("/api/orders/<int:oid>", methods=["DELETE"])
def delete_order(oid):
    db = next(get_db())
    try:
        o = db.query(Order).filter(Order.id == oid).first()
        if not o:
            return jsonify({"error": "Commande non trouvée"}), 404
        db.delete(o)
        db.commit()
        return jsonify({"message": "Commande supprimée"})
    finally:
        db.close()
# -------- Suppliers CRUD --------
@app.route("/api/suppliers", methods=["GET"])
def get_suppliers():
    db = next(get_db())
    try:
        rows = db.query(Supplier).all()
        return jsonify([{
            "id": s.id,
            "name": s.name,
            "email": s.email,
            "phone": s.phone
        } for s in rows])
    finally:
        db.close()


@app.route("/api/suppliers", methods=["POST"])
def create_supplier():
    db = next(get_db())
    try:
        data = request.json
        s = Supplier(name=data["name"], email=data.get("email"), phone=data.get("phone"))
        db.add(s)
        db.commit()
        db.refresh(s)
        return jsonify({"id": s.id, "name": s.name, "email": s.email, "phone": s.phone}), 201
    finally:
        db.close()


@app.route("/api/suppliers/<int:sid>", methods=["PUT"])
def update_supplier(sid):
    db = next(get_db())
    try:
        s = db.query(Supplier).filter(Supplier.id == sid).first()
        if not s:
            return jsonify({"error": "Fournisseur non trouvé"}), 404
        data = request.json
        s.name = data.get("name", s.name)
        s.email = data.get("email", s.email)
        s.phone = data.get("phone", s.phone)
        db.commit()
        return jsonify({"id": s.id, "name": s.name, "email": s.email, "phone": s.phone})
    finally:
        db.close()


@app.route("/api/suppliers/<int:sid>", methods=["DELETE"])
def delete_supplier(sid):
    db = next(get_db())
    try:
        s = db.query(Supplier).filter(Supplier.id == sid).first()
        if not s:
            return jsonify({"error": "Fournisseur non trouvé"}), 404
        db.delete(s)
        db.commit()
        return jsonify({"message": "Fournisseur supprimé"})
    finally:
        db.close()

# -------- Sales Fact --------
@app.route("/api/sales-fact/rebuild", methods=["POST"])
def rebuild_sales_fact():
    db = next(get_db())
    try:
        db.execute(text("TRUNCATE TABLE sales_fact"))
        db.execute(text("""
            INSERT INTO sales_fact (
                order_id,
                menu_item_id,
                menu_item,
                quantity,
                total,
                order_date,
                source_system,
                is_fake,
                created_at
            )
            SELECT
                o.id AS order_id,
                oi.menu_item_id,
                oi.menu_item_name AS menu_item,
                oi.quantity,
                oi.total_price AS total,
                o.order_date,
                'manual' AS source_system,
                0 AS is_fake,
                NOW() AS created_at
            FROM orders o
            JOIN order_items oi ON o.id = oi.order_id
        """))
        db.commit()
        return jsonify({"message": "✅ sales_fact reconstruit avec succès"})
    except Exception as e:
        db.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()

@app.route("/api/sales-fact", methods=["GET"])
def get_sales_fact():
    db = next(get_db())
    try:
        limit = int(request.args.get("limit", 20))
        start_date = request.args.get("start_date")
        end_date = request.args.get("end_date")

        q = db.query(Sale)
        if start_date:
            try:
                q = q.filter(Sale.order_date >= datetime.fromisoformat(start_date))
            except ValueError:
                return jsonify({"error": "Format start_date invalide"}), 400
        if end_date:
            try:
                q = q.filter(Sale.order_date <= datetime.fromisoformat(end_date))
            except ValueError:
                return jsonify({"error": "Format end_date invalide"}), 400

        rows = q.order_by(Sale.order_date.desc()).limit(limit).all()

        return jsonify([
            {
                "id": r.id,
                "order_id": r.order_id,
                "menu_item_id": r.menu_item_id,
                "menu_item": r.menu_item,
                "quantity": int(r.quantity),
                "total": float(r.total),
                "order_date": r.order_date.isoformat() if r.order_date else None,
                "source_system": r.source_system,
                "is_fake": bool(r.is_fake),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ])
    finally:
        db.close()

# -------- Purchase Needs --------
@app.route("/api/purchase/calculate-needs", methods=["GET"])
def calculate_needs():
    db = next(get_db())
    try:
        period = int(request.args.get("period", 7))
        results = []

        forecasts = db.query(ForecastSale).filter(ForecastSale.period == period).all()

        for forecast in forecasts:
            ingredient = db.query(Ingredient).filter(Ingredient.id == forecast.ingredient_id).first()
            stock = db.query(Inventory).filter(Inventory.ingredient_id == forecast.ingredient_id).first()

            current_qty = stock.quantity if stock else 0
            shortage = forecast.forecast_qty - current_qty

            if shortage > 0:
                supplier_item = (
                    db.query(SupplierItem)
                    .filter(SupplierItem.name == ingredient.name)
                    .first()
                )

                results.append({
                    "ingredient": ingredient.name,
                    "needed": float(forecast.forecast_qty),
                    "in_stock": float(current_qty),
                    "to_buy": float(shortage),
                    "unit": supplier_item.unit if supplier_item else None,
                    "supplier": supplier_item.supplier_id if supplier_item else None,
                    "unit_price": float(supplier_item.unit_price) if supplier_item else None,
                    "total_cost": float(shortage * supplier_item.unit_price) if supplier_item else None,
                })

        return jsonify({"period": period, "purchase_needs": results})
    finally:
        db.close()

# -------- Export PDF --------
@app.route("/api/export/pdf", methods=["GET"])
def export_pdf():
    # Vérifie dossier static/
    os.makedirs("static", exist_ok=True)

    filename = os.path.join("static", "rapport_delicego.pdf")
    build_pdf(filename)
    return jsonify({"message": "✅ PDF généré", "file": filename})

# -------- Healthcheck --------
@app.route("/", methods=["GET"])
def healthcheck():
    return jsonify({"status": "API DéliceGo OK 🚀"})

if __name__ == "__main__":
    app.run(port=5000, debug=True)
