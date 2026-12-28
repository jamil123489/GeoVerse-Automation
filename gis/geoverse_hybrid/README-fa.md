# خط تولید ترکیبی نقشه دقیق GeoVerse: QGIS + Blender + Gemini

## اصل غیرقابل تغییر
QGIS و داده‌های GIS مرجع نهایی مختصات و هندسه‌اند. Gemini فقط سناریو، استوری‌بورد، توضیح صحنه و ایده حرکت را تولید می‌کند. هیچ مدل مولد تصویر/ویدیو اجازه ندارد مرز، مختصات، شکل کشور یا جای شهرها را بازسازی یا اصلاح کند.

## مسیر تولید
1. داده مرزی تاریخ‌دار و دارای منبع/مجوز را در QGIS باز کنید.
2. CRS منبع را بررسی کنید؛ اگر نامشخص است، تولید را متوقف کنید. CRS را حدس نزنید.
3. هندسه را به EPSG:4326 تبدیل و به GeoPackage یا GeoJSON صادر کنید.
4. در QGIS شکل کشور، همسایه‌ها، جزئیات مرز، نام‌ها و محدوده را با منبع معتبر تطبیق دهید.
5. اعتبارسنجی خودکار را اجرا کنید:
   \`\`\`bash
   python -m pip install geopandas shapely pyproj
   python gis/geoverse_hybrid/validate_boundary.py \
     --input data/geography/afghanistan_boundary.gpkg \
     --layer Afghanistan \
     --source-title "نام دقیق مجموعه داده" \
     --source-url "https://example.org/dataset" \
     --source-date "2025" \
     --licence "مجوز دقیق مجموعه داده" \
     --output output/geoverse-gis
   \`\`\`
   آدرس و مجوز نمونه بالا را با اطلاعات واقعی منبع جایگزین کنید؛ این‌ها منبع واقعی نیستند.
6. فایل GeoJSON و manifest را نگهداری کنید. Manifest منبع، CRS، محدوده، مساحت ژئودزیک، هش فایل و نتیجه آزمون‌ها را ثبت می‌کند.
7. در QGIS نقشه نهایی 2D یا لایه‌های SVG/PDF صادر کنید. برای Blender از خروجی برداری یا GeoJSON و ابزار واردسازی GIS استفاده کنید؛ هندسه را دستی دوباره ترسیم نکنید.
8. در Blender زمین/DEM، نور، بافت، مسیر دوربین و خطوط مرزی برداری را ترکیب کنید. خطوط باید از همان داده تأییدشده بیایند.
9. Gemini برای هر صحنه فقط brief و دستور حرکت دوربین دریافت کند. اگر کلیپ مولد باعث تغییر مرز یا نوشته‌ها شد، آن بخش را نقشه نهایی استفاده نکنید؛ نقشه صحیح را در تدوین روی تصویر کامپوزیت کنید.
10. خروجی را از نظر هندسه، منابع، حقوق استفاده، زیرنویس، صدا و پخش کامل بررسی کنید.

## نکته مهم درباره مرزها
- EPSG:4326 سیستم مختصات است، نه تضمین صحت منبع.
- محدوده و مساحت در اسکریپت فقط آزمون معقول‌بودن‌اند؛ تأیید حقوقی یا سیاسی مرز نیستند.
- Natural Earth برای نقشه‌های نمای کلی مناسب است، اما مرز تعمیم‌یافته را نباید تحدید حدود دقیق معرفی کرد.
- مرزهای تاریخی باید لایه جداگانه، تاریخ اعتبار، سند مرجع و سطح عدم‌قطعیت داشته باشند. مرز امروز را به گذشته تعمیم ندهید.
- هر تغییر در داده باید در QGIS و گزارش منابع ثبت شود.

## دستور ثابت Gemini
Use the supplied GIS-rendered map as the immutable geographic reference. Do not redraw, reinterpret, warp, regenerate or move any border, coordinate, city, river or label. Your task is to propose cinematic camera motion, lighting, atmosphere and transitions around the supplied map. If image-to-video generation alters the map geometry or labels, treat that output as unusable for cartographic evidence; the exact GIS map will be composited in post-production.
