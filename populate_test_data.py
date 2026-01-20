# populate_test_data.py
import os
import django
import random
from datetime import datetime, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pocket_tracker.settings')
django.setup()

from django.contrib.auth.models import User
from budget.models import Category, Expense
from django.db.models import Sum

def create_or_get_user(username='andy', email='andy@example.com', password='pocket123!'):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={'email': email, 'is_staff': True, 'is_superuser': True}
    )
    if created:
        user.set_password(password)
        user.save()
        print(f"Utilisateur créé : {username} / mot de passe : {password}")
    else:
        print(f"Utilisateur existant : {username}")
    return user

def populate():
    user = create_or_get_user()

    # Catégories (en Ariary)
    categories_names = [
        "Nourriture & Courses",
        "Transport",
        "Logement & Factures",
        "Loisirs & Sorties",
        "Santé",
        "Téléphone & Internet",
        "Salaire / Revenus",      # pour les entrées
        "Épargne",
    ]

    categories = {}
    for name in categories_names:
        cat, _ = Category.objects.get_or_create(name=name, user=user)
        categories[name] = cat
        print(f"Catégorie : {name}")

    # Données de test (montants en Ariary)
    transactions = [
        # Dépenses (positif)
        {"amount": 48000,   "desc": "Courses à Shoprite",              "cat": "Nourriture & Courses", "days_ago": 2},
        {"amount": 18000,   "desc": "Taxi Anosibe → 67ha",             "cat": "Transport",            "days_ago": 1},
        {"amount": 400000,  "desc": "Loyer janvier 2026",              "cat": "Logement & Factures",  "days_ago": 5},
        {"amount": 22000,   "desc": "Cinéma + popcorn",                "cat": "Loisirs & Sorties",    "days_ago": 3},
        {"amount": 35000,   "desc": "Pharmacie (paracétamol + sirop)", "cat": "Santé",                "days_ago": 4},
        {"amount": 28000,   "desc": "Forfait data Orange 5Go",         "cat": "Téléphone & Internet", "days_ago": 7},
        {"amount": 65000,   "desc": "Essence moto",                    "cat": "Transport",            "days_ago": 6},
        {"amount": 12000,   "desc": "Café + beignet au boulot",        "cat": "Nourriture & Courses", "days_ago": 8},
        
        # Revenus (négatif pour les distinguer)
        {"amount": -1500000, "desc": "Salaire mensuel janvier",       "cat": "Salaire / Revenus",    "days_ago": 10},
        {"amount": -50000,   "desc": "Vente vieux téléphone",         "cat": "Salaire / Revenus",    "days_ago": 12},
    ]

    today = datetime.now().date()

    for t in transactions:
        date = today - timedelta(days=t["days_ago"])
        Expense.objects.create(
            user=user,
            category=categories[t["cat"]],
            amount=Decimal(str(t["amount"])),  # conversion safe
            description=t["desc"],
            date=date
        )
        sign = "+" if t["amount"] > 0 else ""
        print(f"{sign}{t['amount']:,} Ar → {t['desc']} ({date})")

    # Résumé
    total_depenses = Expense.objects.filter(user=user, amount__gt=0).aggregate(total=Sum('amount'))['total'] or Decimal(0)
    total_revenus  = Expense.objects.filter(user=user, amount__lt=0).aggregate(total=Sum('amount'))['total'] or Decimal(0)
    solde = total_revenus + total_depenses

    print("\n" + "═" * 70)
    print("RÉSUMÉ DES DONNÉES AJOUTÉES")
    print(f"Utilisateur     : {user.username}")
    print(f"Catégories      : {len(categories)}")
    print(f"Transactions    : {len(transactions)}")
    print(f"Total dépenses  : {total_depenses:>12,.0f} Ar")
    print(f"Total revenus   : {total_revenus:>12,.0f} Ar")
    print(f"Solde actuel    : {solde:>12,.0f} Ar")
    print("═" * 70)

if __name__ == "__main__":
    populate()