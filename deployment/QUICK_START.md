# 🚀 Quick Start Deployment Guide

## 📦 What You Have

1. **Website Files**: `/app/Nigerland-consulate-main/`
2. **Database Schema**: `/app/deployment/updated_database.sql`
3. **Your Data**: `/app/deployment/exported_data.sql`
4. **Full Package**: `/app/deployment_package.zip`
5. **Guide**: `/app/deployment/DEPLOYMENT_GUIDE.md`

---

## ⚡ 5-Step Quick Deployment

### 1️⃣ **Database** (5 minutes)
```
✅ Open fasthost cPanel → phpMyAdmin
✅ Import: updated_database.sql
✅ Import: exported_data.sql
```

### 2️⃣ **Files** (10 minutes)
```
✅ Open FileZilla
✅ Connect to your fasthost FTP
✅ Upload all files from Nigerland-consulate-main/ to public_html/
```

### 3️⃣ **Configure** (3 minutes)
```
✅ Edit: Api/config/database.php
   - Update database name
   - Update MySQL username
   - Update MySQL password

✅ Edit: Api/paystack_config.php
   - Add your Paystack secret key
   - Add your Paystack public key
```

### 4️⃣ **Test** (2 minutes)
```
✅ Visit: https://yourdomain.com
✅ Test newsletter subscription
✅ Check 2026 conference pages
✅ Verify ebook prices
```

### 5️⃣ **Admin Panel** (Choose one)
```
Option A: Keep on Emergent (easiest)
   → https://admindash-portal.preview.emergentagent.com

Option B: Build & Deploy React (advanced)
   → Build static files
   → Upload to subdomain
   
Option C: Use Emergent temporarily, upgrade hosting later
```

---

## 🗂️ Files You Must Update

### **CRITICAL - Won't work without these:**

#### 1. `Api/config/database.php`
```php
$host = 'localhost';
$dbname = 'YOUR_DB_NAME';      // ← CHANGE THIS
$username = 'YOUR_DB_USER';    // ← CHANGE THIS
$password = 'YOUR_DB_PASS';    // ← CHANGE THIS
```

#### 2. `Api/paystack_config.php`
```php
$paystack_secret_key = "sk_live_XXXXX";  // ← ADD YOUR KEY
$paystack_public_key = "pk_live_XXXXX";  // ← ADD YOUR KEY
```

---

## ✅ What's Already Done

✅ 2026 conferences added  
✅ Conference pages made dynamic  
✅ Ebook prices updated  
✅ Newsletter system implemented  
✅ Payment amounts fixed  
✅ Database schema created  
✅ Data exported  
✅ Newsletter API created  

---

## 📋 Deployment Checklist

**Before uploading:**
- [ ] Have FTP credentials ready
- [ ] Have database credentials ready
- [ ] Have Paystack API keys ready
- [ ] Backup current site (if exists)

**After uploading:**
- [ ] Database imported successfully
- [ ] Config files updated
- [ ] Website loads at yourdomain.com
- [ ] Newsletter works
- [ ] Conferences show 2026 details
- [ ] Payments process correctly

---

## 🆘 Quick Fixes

**Newsletter not working?**
```
→ Check if subscribe_newsletter.php was uploaded
→ Check database table exists: newsletter_subscribers
```

**Database errors?**
```
→ Verify credentials in Api/config/database.php
→ Check database name matches cPanel
```

**Payments failing?**
```
→ Verify Paystack keys in Api/paystack_config.php
→ Check if using LIVE keys (not test keys)
```

---

## 📞 Need Help?

**Read full guide**: `/app/deployment/DEPLOYMENT_GUIDE.md`

**Common issues solved there:**
- Database connection problems
- FTP upload issues
- Permission errors
- Admin panel setup options

---

## 🎯 Your Current Setup

**Main Domain**: Your fasthost domain  
**Admin Panel**: Currently on Emergent  
**Database**: MySQL on fasthost  
**Hosting**: Shared hosting (PHP + MySQL)  

---

## 💡 Pro Tips

1. **Test locally first** - Use XAMPP/WAMP to test before uploading
2. **Keep backups** - Always backup before making changes
3. **Use SSL** - Enable free SSL in cPanel (Let's Encrypt)
4. **Monitor errors** - Check cPanel Error Log regularly
5. **Update regularly** - Keep PHP version updated

---

**Ready to deploy?** Start with Step 1 above!

**Questions?** Check the full DEPLOYMENT_GUIDE.md for detailed instructions.

**Good luck! 🚀**
