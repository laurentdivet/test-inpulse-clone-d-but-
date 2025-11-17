import { Link } from "react-router-dom";

export default function Navbar() {
  return (
    <nav className="bg-white shadow-md fixed top-0 left-0 w-full z-50">
      <div className="max-w-6xl mx-auto px-4 py-3 flex justify-between items-center">
        <Link to="/" className="text-orange-500 font-bold text-xl">Délice’Go</Link>
        <div className="flex gap-6 text-gray-700 font-medium">
          <Link to="/">Accueil</Link>
          <Link to="/menu">Menu</Link>
          <Link to="/stores">Magasins</Link>
          <Link to="/login" className="text-orange-500">Connexion</Link>
        </div>
      </div>
    </nav>
  );
}
