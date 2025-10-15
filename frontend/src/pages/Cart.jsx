import React from "react";
import { release } from "../api";

export default function Cart(){
  // Cart minimal en mémoire locale (placeholder)
  return (
    <div style={{padding:16}}>
      <h1>Panier</h1>
      <p>Prototype : la réservation est côté serveur via /cart/reserve</p>
      <button onClick={()=>release(1001,1)}>Retirer un article exemple</button>
    </div>
  );
}
