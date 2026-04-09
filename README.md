# DevTeam Monitor

DevTeam Monitor - manager va developerlar uchun loyiha, vazifa, deadline va task approval jarayonini boshqaradigan Django web-ilova.

## Qisqacha tavsif

Tizim manager va developer ishini bitta workspace ichida ajratilgan bo'limlar bilan boshqaradi:

- manager loyiha yaratadi va developerlarni qo'shadi
- vazifa faqat loyiha ichidan yaratiladi
- developer vazifani topshiradi
- manager topshirilgan vazifani tasdiqlaydi
- aktiv va tugatilgan loyihalar alohida bo'limlarda ko'rsatiladi
- interfeys `uz`, `ru`, `en` tillarda ishlaydi

## Texnologiyalar

- Backend: Django 5.1.6
- Frontend: HTML, CSS, JavaScript, Bootstrap 5
- Database: SQLite
- Admin UI: django-jazzmin
- Upload: Django media files
- Optional notification: Telegram Bot API

## Asosiy imkoniyatlar

### Manager uchun

- yangi loyiha yaratish
- loyihani o'chirish
- loyiha ichidan vazifa qo'shish
- vazifani o'chirish
- developer yaratish
- developer profilini ko'rish
- topshirilgan vazifani tasdiqlash
- `Loyihalar` bo'limida faqat tugallanmagan loyihalarni ko'rish
- `Bajarildi` bo'limida tugagan loyihalarni ko'rish
- `Deadline alerts` bo'limida kechikkan vazifalarni ko'rish
- `Developer holati` bo'limida developer statistikalarini ko'rish

### Developer uchun

- bosh sahifada faqat eng yaqin 2 ta tugallanmagan vazifani ko'rish
- `Loyihalar` bo'limida faqat tugallanmagan loyihalarni ko'rish
- `Tugatilgan loyihalar` bo'limida tugagan loyihalarni ko'rish
- `Mening vazifalarim` bo'limida faqat tugallanmagan vazifalarni ko'rish
- `Bajarildi` bo'limida tugatilgan vazifalarni ko'rish
- `Yaqin deadline` bo'limida yaqin muddatli vazifalarni ko'rish
- submission file yuklash va komment yozish
- o'z profilini tahrirlash

## Dashboard strukturası

### Manager dashboard

- bosh sahifada faqat oxirgi 3 ta tugallanmagan loyiha preview turadi
- tugagan loyihalar dashboardda chiqmaydi
- to'liq aktiv loyiha ro'yxati `manager/projects/`
- tugagan loyihalar `manager/completed/`

### Developer dashboard

- bosh sahifada faqat deadline bo'yicha eng yaqin 2 ta tugallanmagan vazifa turadi
- tugagan vazifalar dashboardga chiqmaydi
- aktiv loyihalar `developer/projects/`
- tugagan loyihalar `developer/projects/completed/`
- tugallanmagan vazifalar `developer/tasks/`
- tugagan vazifalar `developer/completed/`

## Tizim logikasi

- vazifa faqat loyiha detail sahifasi ichidan qo'shiladi
- loyiha progressi `bajarilgan tasklar / jami tasklar` bo'yicha hisoblanadi
- developer kartasidagi loyiha progressi faqat o'sha developerga tegishli tasklar asosida hisoblanadi
- manager yangi vazifa qo'shsa loyiha foizi avtomatik qayta hisoblanadi
- developer `Bajarildi` ni tanlasa task darhol yakunlanmaydi
- task manager tasdig'iga yuboriladi va tasdiqlanmaguncha `Jarayonda` turadi
- manager tasdiqlagachgina task `Bajarildi` bo'ladi
- developer loyiha detail ichida umumiy task jadvalini ko'rmaydi
- manager esa loyiha ichida to'liq task jadvalini ko'radi

## Rollar va cheklovlar

### Manager

- developer yarata oladi
- developer profilini tahrirlay olmaydi
- o'z manager profilini tahrirlay oladi
- taskni global formadan emas, faqat loyiha ichidan qo'shadi

### Developer

- faqat o'ziga biriktirilgan vazifa va loyihalarni ko'radi
- managerning boshqa loyihalarini ko'ra olmaydi
- manager profilidagi loyiha ro'yxatini ko'ra olmaydi
- `Jamoadan chiqarish` tugmasini ko'rmaydi
- profilni faqat sidebar’dagi `Profilni tahrirlash` orqali o'zgartiradi

## Ko'p tillilik

Tizimda 3 ta til bor:

- `uz` - O'zbekcha
- `ru` - Русский
- `en` - English

Til selector topbar ichida `Server vaqti` yonida joylashgan va tanlangan til sessiyada saqlanadi.

Tarjima qamrovi:

- sidebar menyulari
- topbar matnlari
- manager va developer bo'limlari
- deadline label'lari
- task detail yozuvlari
- asosiy form label'lari

Tarjimalar `backend/translations.py` ichida saqlanadi.

## Vazifa tasdiqlash oqimi

1. Developer taskni topshiradi.
2. Agar `Bajarildi` statusi tanlansa, task avtomatik `Jarayonda` bo'lib qoladi.
3. `completion_requested` holati yoqiladi.
4. Manager task detail sahifasidan tasdiqlaydi.
5. Shundan keyin task `Bajarildi` bo'ladi.

Bu oqim statistikalar va loyiha progressi erta oshib ketmasligi uchun ishlatiladi.

## Asosiy URLlar

### Manager

- `/` - manager dashboard
- `/manager/projects/` - tugallanmagan loyihalar
- `/manager/completed/` - tugagan loyihalar
- `/manager/deadlines/` - deadline alerts
- `/manager/developers/` - developer holati
- `/projects/new/` - loyiha yaratish
- `/projects/<id>/` - loyiha detail
- `/developers/new/` - developer yaratish
- `/managers/<id>/` - manager profili
- `/profiles/<id>/edit/` - manager profili tahriri

### Developer

- `/` - developer dashboard
- `/developer/projects/` - tugallanmagan loyihalar
- `/developer/projects/completed/` - tugagan loyihalar
- `/developer/upcoming/` - yaqin deadline
- `/developer/tasks/` - tugallanmagan vazifalar
- `/developer/completed/` - tugagan vazifalar
- `/developers/<id>/` - developer profili
- `/profiles/<id>/edit/` - o'z profilini tahrirlash

## Loyiha strukturasi

```text
dasturiy muhit/
├── backend/
│   ├── admin.py
│   ├── context_processors.py
│   ├── forms.py
│   ├── middleware.py
│   ├── models.py
│   ├── notifications.py
│   ├── tests.py
│   ├── translations.py
│   ├── urls.py
│   ├── views.py
│   ├── management/commands/seed_demo.py
│   └── templatetags/
├── config/
├── database/
├── frontend/templates/
├── media/
├── static/
├── manage.py
├── README.md
└── requirements.txt
```

## O'rnatish va ishga tushirish

1. Kutubxonalarni o'rnating:

```powershell
python -m pip install -r requirements.txt
```

2. Migratsiyalarni bajaring:

```powershell
python manage.py migrate
```

3. Demo ma'lumotlarni yuklang:

```powershell
python manage.py seed_demo
```

4. Serverni ishga tushiring:

```powershell
python manage.py runserver
```

5. Brauzerda oching:

```text
http://127.0.0.1:8000/
```

## Demo loginlar

```text
Admin:      admin / admin123
Manager:    manager / manager123
Backend 1:  backend / dev123
Backend 2:  backend2 / dev123
Backend 3:  backend3 / dev123
Frontend 1: frontend / dev123
Frontend 2: frontend2 / dev123
AI 1:       ai1 / dev123
AI 2:       ai2 / dev123
QA:         qa / dev123
```

## Telegram notification

Telegram xabar yuborish ixtiyoriy:

```powershell
$env:TELEGRAM_BOT_TOKEN="bot_token"
$env:TELEGRAM_CHAT_ID="chat_id"
python manage.py runserver
```

Agar developer profilida `telegram_chat_id` bo'lsa, xabar o'sha developerga yuboriladi. Aks holda umumiy `TELEGRAM_CHAT_ID` ishlatiladi.

## Test va tekshiruv

Asosiy tekshiruv buyruqlari:

```powershell
python manage.py check
python manage.py test backend
```

Testlar quyidagilarni yopadi:

- loyiha o'chirish huquqlari
- progressning qayta hisoblanishi
- fixed project bilan task yaratish
- manager approval oqimi
- til almashtirish
- developer visibility cheklovlari
- manager/developer bo'limlari bo'yicha ajratilgan sahifalar
- aktiv va tugagan loyiha/vazifa bo'limlari

## Eslatmalar

- SQLite fayli `database/db.sqlite3` ichida saqlanadi
- upload fayllar `media/` papkasiga tushadi
- admin panel uchun Jazzmin ishlatiladi
