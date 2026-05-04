# Blog API (Django REST Framework)

To'liq funksional **Blog platformasi** REST API. Foydalanuvchilar ro'yxatdan o'tib, postlar yarata oladi, ularga like/dislike qo'yadi, sevimlilarga qo'shadi, izoh yozadi va oxirgi ko'rilgan postlarini kuzatib boradi. Loyiha JWT autentifikatsiyasi, Redis keshlash, PostgreSQL ma'lumotlar bazasi va Docker konteynerizatsiyasi bilan jihozlangan.

---

## Mundarija

- [Asosiy imkoniyatlar](#asosiy-imkoniyatlar)
- [Texnologiyalar](#texnologiyalar)
- [Loyiha tuzilishi](#loyiha-tuzilishi)
- [O'rnatish](#ornatish)
  - [Lokal ishga tushirish](#lokal-ishga-tushirish)
  - [Docker orqali ishga tushirish](#docker-orqali-ishga-tushirish)
- [Muhit o'zgaruvchilari (.env)](#muhit-ozgaruvchilari-env)
- [API endpointlar](#api-endpointlar)
- [Autentifikatsiya](#autentifikatsiya)
- [Keshlash (Redis)](#keshlash-redis)
- [API hujjatlari](#api-hujjatlari)
- [Muallif](#muallif)

---

## Asosiy imkoniyatlar

### 👤 Users (Foydalanuvchilar)
- Ro'yxatdan o'tish (`SignUp`) — username, email, password validatsiyasi bilan
- Tizimga kirish (`Login`) — JWT `access` va `refresh` token qaytaradi
- Tizimdan chiqish (`Logout`) — refresh token blacklistga tushadi
- Profilni ko'rish va tahrirlash (rasm, bio, ism-familiya)
- Parolni o'zgartirish
- Access tokenni yangilash (`token-refresh`)

### 📝 Posts (Postlar)
- Postlar uchun to'liq CRUD (yaratish, ko'rish, yangilash, o'chirish)
- **Soft delete** — post haqiqatda o'chmaydi, `is_deleted=True` bo'ladi
- Sarlavha va mazmun bo'yicha qidiruv (`?search=`)
- Muallif bo'yicha filtrlash (`?author=username`)
- Yaratilgan sana bo'yicha tartiblash (`?ordering=-created_at`)
- Postga rasm yuklash imkoniyati
- Har bir ko'rishda `view_count` avtomatik oshadi

### ❤️ Like / Dislike
- Bitta foydalanuvchi bitta postga faqat bitta ovoz beradi (`unique_together`)
- `like` ni `dislike` ga (yoki aksincha) almashtirish imkoniyati
- Postning umumiy like/dislike sonini real vaqtda hisoblash

### ⭐ Favorites (Sevimlilar)
- Postni sevimlilarga qo'shish / olib tashlash
- Foydalanuvchining barcha sevimli postlari ro'yxati

### 👁 Recently Viewed (Oxirgi ko'rilganlar)
- Foydalanuvchi ko'rgan postlar avtomatik saqlanadi
- Oxirgi 10 ta ko'rilgan post chiqariladi

### 💬 Comments (Izohlar)
- Post ostiga izoh qoldirish
- O'z izohini tahrirlash / o'chirish (faqat muallif)
- Postga tegishli barcha izohlarni ko'rish

---

## Texnologiyalar

| Toifa | Texnologiya |
|---|---|
| Backend | Django 6.0, Django REST Framework |
| Auth | `djangorestframework-simplejwt` (JWT + token blacklist) |
| Database | PostgreSQL 15 (`psycopg2-binary`) |
| Cache | Redis 7 (`django-redis`) |
| Docs | `drf-yasg` (Swagger / ReDoc) |
| Admin UI | `django-jazzmin` |
| Media | Pillow |
| Config | `python-dotenv` |
| DevOps | Docker, Docker Compose |

---

## Loyiha tuzilishi

```
.
├── config/                 # Asosiy Django sozlamalari
│   ├── settings.py         # DB, JWT, REST_FRAMEWORK, Redis
│   └── urls.py             # Asosiy router + Swagger/ReDoc
│
├── users/                  # Foydalanuvchi ilovasi
│   ├── models.py           # CustomUser (AbstractUser + bio, image)
│   ├── serializers.py      # SignUp, Profile, ChangePassword
│   ├── views.py            # Auth endpointlar
│   └── urls.py
│
├── posts/                  # Blog ilovasi
│   ├── models.py           # Post, Like, Favorite, RecentlyViewed, Comment
│   ├── serializers.py
│   ├── views.py            # CRUD + Like/Favorite/Comment
│   └── urls.py
│
├── media/                  # Yuklangan rasmlar (user avatar, post rasmi)
├── Dockerfile
├── docker-compose.yml      # web + db (Postgres) + redis
├── requirements.txt
├── manage.py
└── .env                    # SECRET_KEY, DB_*, ...
```

---

## O'rnatish

### Lokal ishga tushirish

**1. Repozitoriyani klonlang**
```bash
git clone <repo-url>
cd "6-oy imthon DRF"
```

**2. Virtual muhit yarating va aktivlashtiring**
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate
```

**3. Kutubxonalarni o'rnating**
```bash
pip install -r requirements.txt
```

**4. `.env` fayl yarating** (pastdagi [namuna](#muhit-ozgaruvchilari-env) bo'yicha)

**5. Migratsiyalarni bajaring**
```bash
python manage.py migrate
```

**6. Superuser yarating**
```bash
python manage.py createsuperuser
```

**7. Serverni ishga tushiring**
```bash
python manage.py runserver
```

Server: http://127.0.0.1:8000/

> **Eslatma:** lokal ishlash uchun `settings.py` da `CACHES` ning `LOCATION` ni `redis://127.0.0.1:6379/0` ga o'zgartiring yoki Redisni Docker orqali `docker run -p 6379:6379 redis:7` bilan ishga tushiring.

---

### Docker orqali ishga tushirish

Eng oson va tavsiya etiladigan usul — uchta servis (`web`, `db`, `redis`) bir buyruq bilan ko'tariladi:

```bash
docker-compose up --build
```

Birinchi marta ishga tushganda migratsiyalarni bajarish:
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

Konteynerlarni to'xtatish:
```bash
docker-compose down
```

---

## Muhit o'zgaruvchilari (.env)

Loyiha root papkasida `.env` fayl yarating:

```env
# Django
SECRET_KEY=your-very-secret-django-key

# Database (PostgreSQL)
DB_NAME=blogsayt
DB_USER=blogsaytuser
DB_PASSWORD=blogsaytpassword
DB_HOST=db          # Docker uchun: db | Lokal uchun: localhost
DB_PORT=5432
```

> ⚠️ `.env` fayl `.gitignore` ichida — uni Git'ga **qo'shmang**.

---

## API endpointlar

### 🔐 Users — `/api/users/`

| Metod | URL | Ruxsat | Tavsif |
|---|---|---|---|
| `POST` | `/signup/` | Public | Ro'yxatdan o'tish |
| `POST` | `/login/` | Public | Tizimga kirish (JWT) |
| `POST` | `/logout/` | Auth | Tizimdan chiqish |
| `GET` | `/profile/` | Auth | Profilni ko'rish |
| `PATCH` | `/profile-update/` | Auth | Profilni yangilash |
| `POST` | `/change-password/` | Auth | Parolni almashtirish |
| `POST` | `/token-refresh/` | Public | `access` tokenni yangilash |

### 📰 Posts — `/api/posts/`

| Metod | URL | Ruxsat | Tavsif |
|---|---|---|---|
| `GET` | `/` | Public | Postlar ro'yxati (`?search=`, `?author=`, `?ordering=`) |
| `POST` | `/` | Auth | Yangi post yaratish |
| `GET` | `/<id>/` | Public | Post tafsilotlari (view_count +1) |
| `PUT` | `/<id>/` | Auth (Owner) | Postni yangilash |
| `DELETE` | `/<id>/` | Auth (Owner) | Postni o'chirish (soft delete) |
| `POST` | `/like/<id>/` | Auth | Like / Dislike (`{"vote": "like"}` yoki `"dislike"`) |
| `GET` | `/favorites/` | Auth | Sevimlilar ro'yxati |
| `POST` | `/favorites/<id>/` | Auth | Sevimlilarga qo'shish |
| `DELETE` | `/favorites/<id>/` | Auth | Sevimlilardan olib tashlash |
| `GET` | `/recently-viewed/` | Auth | Oxirgi ko'rilgan postlar |
| `GET` | `/comments/<post_id>/` | Public | Postga tegishli izohlar |
| `POST` | `/comments/<post_id>/` | Auth | Izoh qo'shish |
| `PUT` | `/comments-detail/<id>/` | Auth (Owner) | Izohni tahrirlash |
| `DELETE` | `/comments-detail/<id>/` | Auth (Owner) | Izohni o'chirish |

---

## Autentifikatsiya

Loyiha **JWT (JSON Web Token)** asosida ishlaydi.

### 1. Login qiling
```http
POST /api/users/login/
Content-Type: application/json

{
    "username": "azizbek",
    "password": "ParoL123!"
}
```

**Javob:**
```json
{
    "status": 200,
    "message": "Muvaffaqiyatli kirdingiz!",
    "access": "eyJ0eXAiOiJKV1Qi...",
    "refresh": "eyJ0eXAiOiJKV1Qi..."
}
```

### 2. Tokendan foydalaning
Har bir himoyalangan endpoint uchun `Authorization` headerga qo'shing:

```http
Authorization: Bearer eyJ0eXAiOiJKV1Qi...
```

### Token muddatlari
- **Access token** — 1 soat
- **Refresh token** — 7 kun (rotatsiya + blacklist yoqilgan)

---

## Keshlash (Redis)

`posts` ilovasidagi `GET` so'rovlari Redis orqali keshlanadi:

| Endpoint | Cache key | TTL |
|---|---|---|
| `GET /api/posts/` (filtr/qidiruv bilan) | `posts:<full_path>` | 60 sek |
| `GET /api/posts/<id>/` | `post:<id>` | 120 sek |

Post yaratilganda, yangilanganda yoki o'chirilganda kesh avtomatik tozalanadi (`cache.clear()` / `cache.delete(...)`).

---

## API hujjatlari

Server ishga tushgandan keyin interaktiv hujjatlar quyidagi manzillarda:

- **Swagger UI** → http://127.0.0.1:8000/swagger/
- **ReDoc** → http://127.0.0.1:8000/redoc/
- **Django Admin** → http://127.0.0.1:8000/admin/ (Jazzmin tema bilan)

---

## Muallif

**Umid Jo'rayev** —  Django REST Framework loyihasi.

