"""
Script interactif pour tester les vues SQL du projet.
Exécution : python3 analysis/test_queries.py
"""
import sys, os
# Ajoute la racine du projet au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from dashboard_app import query_mysql




def test_menus_with_orders():
    print("=== Vue: menus_with_orders ===")
    df = query_mysql("SELECT * FROM menus_with_orders;")
    print(df.head(), "\n")


def test_menus_available():
    print("=== Vue: menus_available ===")
    df = query_mysql("SELECT * FROM menus_available;")
    print(df.head(), "\n")


def test_weather_last365d():
    print("=== Vue: weather_last365d ===")
    df = query_mysql("SELECT * FROM weather_last365d;")
    print(df.head(), "\n")


def test_all():
    """Exécuter toutes les vues d’un coup"""
    test_menus_with_orders()
    test_menus_available()
    test_weather_last365d()


def main():
    options = {
        "1": ("menus_with_orders", test_menus_with_orders),
        "2": ("menus_available", test_menus_available),
        "3": ("weather_last365d", test_weather_last365d),
        "4": ("Toutes les vues", test_all),
        "0": ("Quitter", None)
    }

    while True:
        print("\n📊 Menu de test des vues SQL :")
        for key, (label, _) in options.items():
            print(f" {key} - {label}")

        choice = input("\n👉 Choisissez une option : ").strip()

        if choice == "0":
            print("👋 Fin du script.")
            break
        elif choice in options:
            _, func = options[choice]
            func()
        else:
            print("❌ Choix invalide, réessayez.")


if __name__ == "__main__":
    main()
