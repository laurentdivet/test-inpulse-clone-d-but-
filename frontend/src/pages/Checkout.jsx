import React from "react";
import { checkout } from "../api";

export default function Checkout(){
  async function onPay(){
    // Exemple: store_id=1, 2 items
    await checkout(1, [{menu_item_id:101, qty:1},{menu_item_id:102, qty:2}]);
    alert("Commande validée !");
  }
  return (
    <div style={{padding:16}}>
      <h1>Paiement</h1>
      <button onClick={onPay}>Payer & Valider</button>
    </div>
  );
}
