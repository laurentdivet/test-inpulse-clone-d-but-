import React from "react";
import { getOrders } from "../api";

export default function Orders(){
  const [orders,setOrders]=React.useState([]);
  React.useEffect(()=>{
    getOrders(1).then(setOrders);
  },[]);
  return (
    <div style={{padding:16}}>
      <h1>Mes commandes</h1>
      <ul>
        {orders.map(o=>(
          <li key={o.id}>#{o.id} — {o.created_at} — {o.total_items} articles</li>
        ))}
      </ul>
    </div>
  );
}
