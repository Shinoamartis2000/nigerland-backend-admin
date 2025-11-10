# Nigerland Consult - Deployment Guide for fasthost.co.uk

## 📋 Overview

This guide will help you deploy your updated Nigerland website to fasthost.co.uk with:
- Main website on your primary domain
- Admin panel on subdomain (admin.yourdomain.com)
- Updated MySQL database
- All new features (2026 conferences, newsletter, updated prices)

---

## 🗂️ Files to Deploy

### **Main Website Files** (Deploy to public_html or www root)
Location: `/app/Nigerland-consulate-main/`

**Upload these files:**
```
├── index.html
├── conference-registration.html
├── ebook-purchase.html
├── payment.html
├── morelife.html
├── training.html
├── contact.html
├── css/
│   ├── style.css
│   └── components.css
├── js/
│   └── (all JavaScript files)
├── images/
│   └── (all image files)
└── Api/
    ├── config/
    │   └── database.php (UPDATE THIS!)
    ├── subscribe_newsletter.php (NEW!)
    ├── submit_registration.php
    ├── submit_training_registration.php
    ├── submit_morelife.php
    ├── submit_ebook_purchase.php
    ├── contact_submit.php
    ├── initiate_payment.php
    ├── verify_payment.php
    └── (other PHP files)
```

### **Database Files**
Location: `/app/deployment/`

1. `updated_database.sql` - Complete database schema
2. `exported_data.sql` - Your current data

---

## 🚀 Step-by-Step Deployment

### **STEP 1: Backup Your Current Site**

1. Login to fasthost.co.uk cPanel
2. Go to **File Manager**
3. Download a backup of your current `public_html` folder
4. Go to **phpMyAdmin**
5. Export your current database

---

### **STEP 2: Database Setup**

#### A. Access MySQL Database

1. Login to **cPanel**
2. Go to **MySQL Databases**
3. Note your database details:
   - Database name: `nigerland_conference` (or your existing database)
   - Database user: (your MySQL username)
   - Database host: `localhost`

#### B. Import Database Schema

1. Open **phpMyAdmin** from cPanel
2. Select your database
3. Click **Import** tab
4. Upload `/app/deployment/updated_database.sql`
5. Click **Go** to import

#### C. Import Your Data

1. Still in **phpMyAdmin**
2. Click **Import** tab again
3. Upload `/app/deployment/exported_data.sql`
4. Click **Go** to import

#### D. Create Admin User (Optional - if you want to recreate admin)

Run this SQL in phpMyAdmin:
```sql
USE nigerland_conference;

-- Create admin user (password: admin123 - CHANGE THIS!)
INSERT INTO admins (username, password_hash, email, full_name, role, is_active) 
VALUES (
    'admin',
    '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi',  -- password: admin123
    'admin@nigerlandconsult.com',
    'Administrator',
    'super_admin',
    TRUE
);
```

**IMPORTANT**: Change the password after first login!

---

### **STEP 3: Update Database Configuration**

1. Using **FileZilla** or **File Manager**, navigate to:
   ```
   public_html/Api/config/database.php
   ```

2. Update with your fasthost.co.uk database credentials:

```php
<?php
// Database configuration for fasthost.co.uk
$host = 'localhost';  // Usually localhost for shared hosting
$dbname = 'YOUR_DATABASE_NAME';  // e.g., username_nigerland
$username = 'YOUR_MYSQL_USERNAME';
$password = 'YOUR_MYSQL_PASSWORD';

try {
    $pdo = new PDO(
        "mysql:host=$host;dbname=$dbname;charset=utf8mb4",
        $username,
        $password,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]
    );
} catch (PDOException $e) {
    error_log('Database connection failed: ' . $e->getMessage());
    die(json_encode([
        'success' => false,
        'message' => 'Database connection failed'
    ]));
}
?>
```

---

### **STEP 4: Upload Website Files via FileZilla**

#### FTP Connection Settings:
- **Host**: ftp.yourdomain.com (or provided by fasthost)
- **Username**: Your FTP username
- **Password**: Your FTP password
- **Port**: 21 (or 22 for SFTP)

#### Upload Process:

1. Connect to your fasthost FTP
2. Navigate to `public_html` (or `www`)
3. Upload all files from `/app/Nigerland-consulate-main/` 
4. **Make sure to upload**:
   - ✅ All HTML files
   - ✅ All PHP files (especially Api/ folder)
   - ✅ css/ folder
   - ✅ js/ folder
   - ✅ images/ folder
   - ✅ Api/subscribe_newsletter.php (NEW file!)

5. Set correct permissions:
   - Files: 644
   - Folders: 755
   - Api/ folder: 755

---

### **STEP 5: Update Paystack Configuration**

1. Edit `Api/paystack_config.php`:

```php
<?php
// Paystack Configuration
$paystack_secret_key = "YOUR_PAYSTACK_SECRET_KEY";
$paystack_public_key = "YOUR_PAYSTACK_PUBLIC_KEY";
?>
```

2. Get your keys from: https://dashboard.paystack.com/#/settings/developers

---

### **STEP 6: Test Main Website**

Visit your domain: `https://yourdomain.com`

**Test these features:**
1. ✅ Homepage loads correctly
2. ✅ Newsletter subscription works
3. ✅ 2026 conference registration pages show correct details
4. ✅ Ebook prices are correct (Never Again: ₦4,500, etc.)
5. ✅ Contact form submission works
6. ✅ Payment pages display correct amounts

---

### **STEP 7: Admin Panel Setup**

Since fasthost shared hosting doesn't support Node.js/React, you have **3 options**:

#### **Option A: Build React as Static Files (Recommended)**

1. Build the React app:
```bash
cd /app/frontend
yarn build
```

2. Upload the `build/` folder contents to your subdomain folder
3. Configure subdomain to point to this folder

#### **Option B: Keep Admin on Emergent (Easiest)**

- Use existing URL: `https://admindash-portal.preview.emergentagent.com`
- Update API endpoints to point to your fasthost domain
- No additional setup needed

#### **Option C: Create Simple PHP Admin Panel**

- I can create a PHP-based admin panel if needed
- Will take additional time to develop

**Which option would you prefer?** Let me know and I'll provide detailed instructions.

---

### **STEP 8: Configure Subdomain (If using Option A)**

1. Login to cPanel
2. Go to **Subdomains**
3. Create subdomain: `admin.yourdomain.com`
4. Set document root to the build files location
5. Upload React build files there

---

## 🔧 Configuration Files to Update

### 1. Database Connection
File: `Api/config/database.php`
Update: Database credentials

### 2. Paystack Keys
File: `Api/paystack_config.php`
Update: Your Paystack API keys

### 3. SendGrid Email (Optional)
File: `Api/config/email.php` (if using SendGrid)
Update: Your SendGrid API key

---

## 📊 What's New in This Version

### ✅ Updated Features:
1. **2026 Conferences** - 5 new conferences with dynamic content
2. **Ebook Prices** - Updated prices (Never Again: ₦4,500, Three Feet Tall: ₦2,500, etc.)
3. **Newsletter** - Fully functional subscription system
4. **Exact Payments** - Dynamic payment amounts
5. **Team Members** - Updated team section
6. **Projects** - New projects section
7. **Database** - Enhanced schema with new tables

### 📁 New Database Tables:
- `conferences_2026` - New 2026 conferences
- `team_members` - Team information
- `projects` - Company projects
- `announcements` - Site announcements
- `site_config` - Configuration settings

---

## ✅ Post-Deployment Checklist

After deployment, verify:

- [ ] Main website loads correctly
- [ ] Newsletter subscription works and saves to database
- [ ] Conference registration pages show correct 2026 details
- [ ] Ebook prices are updated correctly
- [ ] Payment pages use exact amounts
- [ ] Contact form submissions save to database
- [ ] Paystack payments work correctly
- [ ] All images load properly
- [ ] Mobile responsiveness works
- [ ] SSL certificate is active (https://)

---

## 🐛 Troubleshooting

### Database Connection Errors:
1. Check `Api/config/database.php` credentials
2. Verify database user has correct permissions
3. Check if database name is correct
4. Enable error logging: `error_reporting(E_ALL);`

### Newsletter Not Working:
1. Check if `subscribe_newsletter.php` file was uploaded
2. Verify database table `newsletter_subscribers` exists
3. Check browser console for JavaScript errors
4. Test API directly: visit `yourdomain.com/Api/subscribe_newsletter.php`

### Payment Issues:
1. Verify Paystack keys are correct
2. Check if Paystack is in live mode (not test mode)
3. Verify callback URLs in Paystack dashboard

### Images Not Loading:
1. Check if `images/` folder was uploaded completely
2. Verify file permissions (644 for files, 755 for folders)
3. Check image paths in HTML files

---

## 📞 Support

If you need help:
1. Check fasthost.co.uk documentation
2. Contact fasthost support for server-specific issues
3. Review error logs in cPanel > Error Log

---

## 🔐 Security Recommendations

After deployment:

1. **Change default admin password**
2. **Keep database credentials secure**
3. **Enable SSL certificate** (free with Let's Encrypt via cPanel)
4. **Regular backups** - Use cPanel backup feature
5. **Update Paystack to live keys** (not test keys)
6. **Remove debug files** from Api/ folder

---

## 📝 Next Steps

1. Test all website functionality
2. Set up admin panel (choose option A, B, or C)
3. Configure email notifications (SendGrid or SMTP)
4. Set up regular database backups
5. Configure domain DNS if needed
6. Add Google Analytics (optional)

---

**Deployment Date**: November 10, 2025  
**Version**: 2.0 (Updated with 2026 conferences and newsletter)

Need help with any step? Let me know which part you need assistance with!
