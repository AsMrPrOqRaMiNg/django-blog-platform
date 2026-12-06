# Qələm — Azərbaycan bloq platforması

## Quraşdırma

1. Python 3.12 və ya daha yeni versiyanın quraşdırıldığını yoxlayın.
2. Layihə qovluğunda virtual mühit yaradın və aktivləşdirin:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Layihənin kökündə `.env` faylı yaradın və mühit dəyişənlərini əlavə edin:

   ```dotenv
   SECRET_KEY=burada-guclu-ve-gizli-acar
   DEBUG=True
   ```

   İstehsal mühitində `DEBUG=False` seçin və məxfi açarı repozitoriyaya əlavə etməyin.

4. Asılılıqları quraşdırın:

   ```powershell
   pip install -r requirements.txt
   ```

5. Verilənlər bazası cədvəllərini yaradın:

   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```

6. İdarəçi hesabı yaradın:

   ```powershell
   python manage.py createsuperuser
   ```

7. İnkişaf serverini başladın:

   ```powershell
   python manage.py runserver
   ```

Sayt `http://127.0.0.1:8000/`, idarə paneli isə `http://127.0.0.1:8000/admin/` ünvanında açılır.

## Əsas imkanlar

- Azərbaycan dilində kateqoriya və teq filtrləri, axtarış və səhifələmə.
- İstifadəçi profilləri, yazıların yaradılması və müəllifə məxsus redaktə/silmə.
- Şərhlər, cavablar və AJAX ilə bəyənmə.
- Yazı məzmununda təhlükəsiz HTML filtrasiyası, profil və üz qabığı şəkilləri.
- Əlaqə forması və Django idarə paneli.
