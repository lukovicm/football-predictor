# ⚽ FootPredict – Predykcje Meczów Piłkarskich

Aplikacja webowa z Docker uruchamiana na Raspberry Pi (lub dowolnym hoście z Docker).
Frontend: **Vue 3 + Vuetify** | Backend: **FastAPI** | Dane: **API-Football**

---

## 🚀 Uruchomienie krok po kroku

### 1. Pobierz klucz API (darmowy)
1. Wejdź na: https://dashboard.api-sports.io
2. Zarejestruj się (bezpłatnie)
3. Skopiuj swój klucz API
   > Darmowy plan: **100 zapytań/dzień** — wystarczy na codzienne używanie

### 2. Skonfiguruj klucz
```bash
cp .env.example .env
nano .env   # wstaw swój klucz w miejsce WSTAW_TU_SWOJ_KLUCZ
```

### 3. Zbuduj i uruchom
```bash
docker-compose up --build -d
```

### 4. Otwórz w przeglądarce
```
http://<IP_RASPBERRY>:3000
```

---

## 📱 Interfejs

| Widok | Opis |
|-------|------|
| **Strona główna** | Wybór zakresu dat + ligi → lista meczów |
| **Szczegóły meczu** | Kliknij mecz → pełna analiza predykcji |

## 📊 Dostępne predykcje

- **Wynik meczu** – % wygrana gospodarzy / remis / wygrana gości
- **Bramki** – Over/Under 1.5, 2.5, 3.5 + BTTS (obie strzelą)
- **Rzuty rożne** – Over 8.5 / 10.5 / 12.5
- **Kartki żółte** – Over 2.5 / 3.5 / 4.5
- **Strzały na bramkę** – średnia porównawcza

## 🏆 Obsługiwane ligi

- Premier League (Anglia)
- La Liga (Hiszpania)
- Bundesliga (Niemcy)
- Serie A (Włochy)
- Ligue 1 (Francja)
- Champions League
- Ekstraklasa (Polska)

## 🔧 Zarządzanie

```bash
# Zatrzymaj
docker-compose down

# Logi backendu
docker logs football_backend -f

# Wyczyść cache (jeśli dane są nieaktualne)
docker exec football_backend rm -rf /app/cache/*
```

## 📁 Struktura projektu

```
football-predictor/
├── docker-compose.yml
├── .env                  ← Twój klucz API (nie commituj!)
├── backend/
│   ├── main.py           ← FastAPI + logika predykcji
│   ├── requirements.txt
│   └── Dockerfile
└── frontend/
    ├── src/
    │   ├── views/        ← HomeView, FixtureView
    │   └── components/   ← FixtureCard
    ├── nginx.conf
    └── Dockerfile
```

---

## ⚠️ Ograniczenia darmowego API

- 100 zapytań/dzień
- Cache 6h (automatyczny) zmniejsza zużycie
- Zalecane: sprawdzaj mecze raz dziennie rano
