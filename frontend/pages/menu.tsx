import axios from "axios";
import { useEffect, useState } from "react";

export default function Menu() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    axios.get("http://127.0.0.1:8000/api/menu-items")
      .then(res => setItems(res.data))
      .catch(console.error);
  }, []);

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">🍣 Menu Délice’Go</h1>
      <ul className="grid grid-cols-3 gap-4">
        {items.map((item:any) => (
          <li key={item.id} className="p-4 border rounded-xl shadow-sm hover:shadow-md">
            <h2 className="font-semibold">{item.name}</h2>
            <p>{item.category}</p>
            <p className="text-green-600">{item.selling_price} €</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
