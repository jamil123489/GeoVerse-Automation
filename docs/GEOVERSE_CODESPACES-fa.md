# راه‌اندازی GeoVerse در فضای ابری GitHub Codespaces

این روش برای توسعه و آزمایش GeoVerse بدون نصب Node.js و ابزارهای توسعه روی کمپیوتر شخصی است.

## ایجاد محیط ابری

1. وارد حساب GitHub شوید.
2. مخزن [GeoVerse-Automation](https://github.com/jamil123489/GeoVerse-Automation) را باز کنید.
3. روی **Code** و سپس **Codespaces** کلیک کنید.
4. گزینه **Create codespace on main** را انتخاب کنید.
5. بار اول، Codespaces محیط را از روی فایل `.devcontainer/devcontainer.json` می‌سازد. نصب وابستگی‌ها ممکن است چند دقیقه طول بکشد.

## اجرای استودیو

در ترمینال Codespaces اجرا کنید:

```bash
pnpm ys doctor
pnpm studio
```

وقتی پورت 3000 شناسایی شد، از بخش **Ports** گزینه بازکردن مرورگر را انتخاب کنید.

## نکات مهم

- این محیط برای توسعه و اجرای Studio است؛ به معنی داشتن GPU ابری یا موتور نامحدود تولید ویدیوی AI نیست.
- فایل‌های خروجی را از محیط Codespaces به‌صورت جداگانه دانلود یا در فضای ذخیره‌سازی موردنظر خود نگهداری کنید.
- Codespaces در حساب شخصی GitHub Free دارای سهمیه ماهانه رایگان است: 120 ساعت هسته و 15 گیگابایت‌ماه ذخیره‌سازی. پس از مصرف سهمیه، اجرای محیط متوقف می‌شود مگر این‌که پرداخت و بودجه فعال شده باشد.
- برای جلوگیری از هزینه، در تنظیمات Billing سقف مصرف را بررسی کنید و Codespace را پس از پایان کار Stop کنید.
- هیچ API key پولی را در مخزن GitHub قرار ندهید. در صورت نیاز، از Codespaces Secrets استفاده کنید و فقط پس از بررسی هزینه سرویس، آن را فعال سازید.

منابع رسمی:
- https://docs.github.com/en/codespaces/about-codespaces/what-are-codespaces
- https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
