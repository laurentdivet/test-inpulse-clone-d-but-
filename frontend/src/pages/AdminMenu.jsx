import { useEffect, useState } from "react";
import { api } from "../api";

export default function AdminMenu() {
  const [items, setItems] = useState([]);
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");

  const [form, setForm] = useState({ name: "", category: "", selling_price: "", ean: "" });
  const [editingId, setEditingId] = useState(null);

  const load = async () => {
    setLoading(true);
    setErr("");
    try {
      const res = await api.get("/api/menu-items/", { params: { q } });
      setItems(res.data);
    } catch {
      setErr("Impossible de charger les plats.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []); // initial

  const onCreate = async (e) => {
    e.preventDefault();
    setErr("");
    try {
      const payload = {
        name: form.name,
        category: form.category,
        selling_price: Number(form.selling_price),
        ean: form.ean || null,
      };
      await api.post("/api/menu-items/", payload);
      setForm({ name: "", category: "", selling_price: "", ean: "" });
      await load();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Erreur création");
    }
  };

  const onEdit = (item) => {
    setEditingId(item.id);
    setForm({
      name: item.name,
      category: item.category,
      selling_price: item.selling_price,
      ean: item.ean || "",
    });
  };

  const onUpdate = async (e) => {
    e.preventDefault();
    if (!editingId) return;
    setErr("");
    try {
      const payload = {};
      if (form.name !== "") payload.name = form.name;
      if (form.category !== "") payload.category = form.category;
      if (form.selling_price !== "") payload.selling_price = Number(form.selling_price);
      if (form.ean !== "") payload.ean = form.ean;

      await api.put(`/api/menu-items/${editingId}`, payload);
      setEditingId(null);
      setForm({ name: "", category: "", selling_price: "", ean: "" });
      await load();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Erreur mise à jour");
    }
  };

  const onDelete = async (id) => {
    if (!confirm("Supprimer ce plat ?")) return;
    setErr("");
    try {
      await api.delete(`/api/menu-items/${id}`);
      await load();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Erreur suppression");
    }
  };

  return (
    <div className="min-h-screen bg-white">
      <header className="border-b bg-gray-50">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center gap-3">
          <h1 className="text-2xl font-bold text-gray-800">Admin – Menu Items</h1>
          <a href="/menu" className="text-blue-600 hover:underline">← Voir le menu</a>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6 space-y-8">
        {/* Filtres */}
        <section className="flex items-center gap-3">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Filtre (nom/catégorie)…"
            className="border rounded-lg px-3 py-2 w-64"
          />
          <button onClick={load} className="bg-blue-600 text-white rounded-lg px-4 py-2">Rechercher</button>
          <button
            onClick={() => {
              setQ("");
              load();
            }}
            className="border rounded-lg px-4 py-2"
          >
            Réinitialiser
          </button>
        </section>

        {/* Alerte */}
        {err && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-2 rounded">{err}</div>}

        {/* Formulaire Création / Edition */}
        <section className="border rounded-xl p-4">
          <h2 className="font-semibold mb-3">{editingId ? "✏️ Modifier un plat" : "➕ Ajouter un plat"}</h2>
          <form onSubmit={editingId ? onUpdate : onCreate} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input
              className="border rounded-lg px-3 py-2"
              placeholder="Nom"
              value={form.name}
              onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
              required={!editingId}
            />
            <input
              className="border rounded-lg px-3 py-2"
              placeholder="Catégorie"
              value={form.category}
              onChange={(e) => setForm((f) => ({ ...f, category: e.target.value }))}
              required={!editingId}
            />
            <input
              className="border rounded-lg px-3 py-2"
              placeholder="Prix (ex: 8.90)"
              type="number"
              step="0.01"
              min="0"
              value={form.selling_price}
              onChange={(e) => setForm((f) => ({ ...f, selling_price: e.target.value }))}
              required={!editingId}
            />
            <input
              className="border rounded-lg px-3 py-2"
              placeholder="EAN (optionnel)"
              value={form.ean}
              onChange={(e) => setForm((f) => ({ ...f, ean: e.target.value }))}
            />

            <div className="sm:col-span-4 flex gap-2">
              <button type="submit" className="bg-green-600 text-white rounded-lg px-4 py-2">
                {editingId ? "Mettre à jour" : "Créer"}
              </button>
              {editingId && (
                <button
                  type="button"
                  className="border rounded-lg px-4 py-2"
                  onClick={() => {
                    setEditingId(null);
                    setForm({ name: "", category: "", selling_price: "", ean: "" });
                  }}
                >
                  Annuler
                </button>
              )}
            </div>
          </form>
        </section>

        {/* Liste */}
        <section className="border rounded-xl">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y">
              <thead className="bg-gray-50 text-left">
                <tr>
                  <th className="px-4 py-2">ID</th>
                  <th className="px-4 py-2">Nom</th>
                  <th className="px-4 py-2">Catégorie</th>
                  <th className="px-4 py-2">Prix (€)</th>
                  <th className="px-4 py-2">EAN</th>
                  <th className="px-4 py-2">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {loading ? (
                  <tr><td className="px-4 py-4" colSpan={6}>⏳ Chargement…</td></tr>
                ) : items.length === 0 ? (
                  <tr><td className="px-4 py-4" colSpan={6}>Aucun plat.</td></tr>
                ) : (
                  items.map((it) => (
                    <tr key={it.id} className="hover:bg-gray-50">
                      <td className="px-4 py-2">{it.id}</td>
                      <td className="px-4 py-2">{it.name}</td>
                      <td className="px-4 py-2">{it.category}</td>
                      <td className="px-4 py-2">{Number(it.selling_price).toFixed(2)}</td>
                      <td className="px-4 py-2">{it.ean || "-"}</td>
                      <td className="px-4 py-2 flex gap-2">
                        <button className="border rounded-lg px-3 py-1" onClick={() => onEdit(it)}>Modifier</button>
                        <button className="bg-red-600 text-white rounded-lg px-3 py-1" onClick={() => onDelete(it.id)}>
                          Supprimer
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}
