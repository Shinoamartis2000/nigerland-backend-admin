-- Nigerland Consult - Updated Database Schema
-- For deployment to fasthost.co.uk MySQL database
-- Date: November 10, 2025

-- Create database
CREATE DATABASE IF NOT EXISTS nigerland_conference;
USE nigerland_conference;

-- ====================
-- CORE TABLES
-- ====================

-- Admin users table
CREATE TABLE IF NOT EXISTS admins (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    role ENUM('super_admin', 'admin', 'editor') DEFAULT 'admin',
    is_active BOOLEAN DEFAULT TRUE,
    last_login DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
);

-- Conference registrations table (2025)
CREATE TABLE IF NOT EXISTS conference_registrations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    reference VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    profession VARCHAR(100) NOT NULL,
    organization VARCHAR(255),
    payment_method ENUM('paystack', 'bank_transfer', 'online-payment') NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    conference_id VARCHAR(100),
    conference_title VARCHAR(255),
    conference_date VARCHAR(100),
    status ENUM('pending', 'paid', 'failed') DEFAULT 'pending',
    payment_reference VARCHAR(255),
    proof_of_payment VARCHAR(500),
    paystack_reference VARCHAR(255),
    paystack_status VARCHAR(50),
    payment_gateway ENUM('paystack', 'bank_transfer') DEFAULT 'bank_transfer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_reference (reference),
    INDEX idx_email (email),
    INDEX idx_status (status)
);

-- 2026 Conferences table
CREATE TABLE IF NOT EXISTS conferences_2026 (
    id INT PRIMARY KEY AUTO_INCREMENT,
    conf_id VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    theme VARCHAR(500),
    description TEXT,
    date_start DATE NOT NULL,
    date_end DATE,
    location VARCHAR(255),
    mode ENUM('online', 'physical', 'hybrid') DEFAULT 'online',
    price DECIMAL(10,2) NOT NULL,
    early_bird_price DECIMAL(10,2),
    early_bird_deadline DATE,
    max_participants INT,
    current_participants INT DEFAULT 0,
    status ENUM('upcoming', 'ongoing', 'completed', 'cancelled') DEFAULT 'upcoming',
    features JSON,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_conf_id (conf_id),
    INDEX idx_status (status),
    INDEX idx_date_start (date_start)
);

-- Newsletter subscribers table
CREATE TABLE IF NOT EXISTS newsletter_subscribers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    status ENUM('active', 'inactive', 'unsubscribed') DEFAULT 'active',
    source VARCHAR(100) DEFAULT 'website',
    subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    unsubscribed_at DATETIME,
    INDEX idx_email (email),
    INDEX idx_status (status)
);

-- Contact form submissions table
CREATE TABLE IF NOT EXISTS contact_submissions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    subject VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    status ENUM('new', 'read', 'replied', 'archived') DEFAULT 'new',
    replied_at DATETIME,
    reply_message TEXT,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_status (status)
);

-- MoreLife sessions table
CREATE TABLE IF NOT EXISTS morelife_sessions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    reference VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    location VARCHAR(255) NOT NULL,
    age INT NOT NULL,
    education_level VARCHAR(100) NOT NULL,
    challenges JSON,
    other_challenge TEXT,
    challenge_cause TEXT NOT NULL,
    challenge_duration VARCHAR(100) NOT NULL,
    trigger_incident TEXT,
    on_medication ENUM('yes', 'no') NOT NULL,
    start_month VARCHAR(50) NOT NULL,
    session_type VARCHAR(100) NOT NULL,
    session_price DECIMAL(10,2) NOT NULL,
    payment_method ENUM('paystack', 'bank_transfer') NOT NULL,
    payment_status ENUM('pending', 'paid', 'failed') DEFAULT 'pending',
    status ENUM('pending', 'confirmed', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_reference (reference),
    INDEX idx_email (email),
    INDEX idx_status (status)
);

-- Training registrations table
CREATE TABLE IF NOT EXISTS training_registrations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    reference VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    profession VARCHAR(100) NOT NULL,
    organization VARCHAR(255),
    position VARCHAR(100),
    experience VARCHAR(50),
    expectations TEXT,
    special_requirements TEXT,
    training_title VARCHAR(255) NOT NULL,
    training_id VARCHAR(100) NOT NULL,
    training_price DECIMAL(10,2) NOT NULL,
    payment_method ENUM('paystack', 'bank_transfer') DEFAULT 'paystack',
    payment_status ENUM('pending', 'paid', 'failed') DEFAULT 'pending',
    status ENUM('pending', 'confirmed', 'completed', 'cancelled') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_reference (reference),
    INDEX idx_email (email),
    INDEX idx_training_id (training_id),
    INDEX idx_status (status)
);

-- Ebook catalog table
CREATE TABLE IF NOT EXISTS ebooks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    ebook_id VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255),
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    cover_image VARCHAR(500),
    pdf_file VARCHAR(500),
    isbn VARCHAR(50),
    pages INT,
    publication_year INT,
    category VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    downloads_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_ebook_id (ebook_id),
    INDEX idx_title (title)
);

-- Ebook purchases table
CREATE TABLE IF NOT EXISTS ebook_purchases (
    id INT PRIMARY KEY AUTO_INCREMENT,
    reference VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    ebook_title VARCHAR(255) NOT NULL,
    ebook_id VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    status ENUM('pending', 'paid', 'failed', 'delivered') DEFAULT 'pending',
    payment_method ENUM('paystack', 'bank_transfer') DEFAULT 'paystack',
    paystack_reference VARCHAR(255),
    payment_date DATETIME,
    delivered_at DATETIME,
    download_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_reference (reference),
    INDEX idx_email (email),
    INDEX idx_ebook_id (ebook_id)
);

-- Payments tracking table
CREATE TABLE IF NOT EXISTS payments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    reference VARCHAR(50) UNIQUE NOT NULL,
    paystack_reference VARCHAR(255),
    type ENUM('conference', 'conference_2026', 'training', 'ebook', 'morelife') NOT NULL,
    item_id VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'NGN',
    status ENUM('pending', 'success', 'failed', 'cancelled') DEFAULT 'pending',
    payment_method ENUM('paystack', 'bank_transfer', 'card', 'transfer') NOT NULL,
    customer_email VARCHAR(255) NOT NULL,
    customer_name VARCHAR(255),
    customer_phone VARCHAR(50),
    metadata JSON,
    verified_at DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_reference (reference),
    INDEX idx_paystack_reference (paystack_reference),
    INDEX idx_status (status),
    INDEX idx_type (type),
    INDEX idx_customer_email (customer_email)
);

-- Team members table
CREATE TABLE IF NOT EXISTS team_members (
    id INT PRIMARY KEY AUTO_INCREMENT,
    member_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    position VARCHAR(255) NOT NULL,
    bio TEXT,
    photo_url VARCHAR(500),
    email VARCHAR(255),
    phone VARCHAR(50),
    linkedin_url VARCHAR(500),
    display_order INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_member_id (member_id),
    INDEX idx_display_order (display_order)
);

-- Projects table
CREATE TABLE IF NOT EXISTS projects (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_id VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    status ENUM('planning', 'in_progress', 'completed', 'on_hold') DEFAULT 'in_progress',
    start_date DATE,
    end_date DATE,
    image_url VARCHAR(500),
    features JSON,
    is_featured BOOLEAN DEFAULT FALSE,
    display_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_project_id (project_id),
    INDEX idx_status (status),
    INDEX idx_display_order (display_order)
);

-- Announcements table
CREATE TABLE IF NOT EXISTS announcements (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    type ENUM('news', 'event', 'alert', 'update') DEFAULT 'news',
    priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
    status ENUM('draft', 'published', 'archived') DEFAULT 'draft',
    published_at DATETIME,
    expires_at DATETIME,
    author_id INT,
    views_count INT DEFAULT 0,
    is_pinned BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_published_at (published_at),
    FOREIGN KEY (author_id) REFERENCES admins(id) ON DELETE SET NULL
);

-- Site configuration table
CREATE TABLE IF NOT EXISTS site_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_key VARCHAR(100) UNIQUE NOT NULL,
    config_value TEXT,
    config_type ENUM('string', 'number', 'boolean', 'json') DEFAULT 'string',
    description TEXT,
    is_public BOOLEAN DEFAULT FALSE,
    updated_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_config_key (config_key),
    FOREIGN KEY (updated_by) REFERENCES admins(id) ON DELETE SET NULL
);

-- ====================
-- INITIAL DATA
-- ====================

-- Insert 2026 Conferences
INSERT INTO conferences_2026 (conf_id, title, theme, description, date_start, date_end, mode, price, status) VALUES
('tax-2026', 'Tax Conference 2026', 'Navigating Nigeria\'s Evolving Tax Landscape', 'Comprehensive online conference on understanding new tax reforms and their implications', '2026-01-15', '2026-01-16', 'online', 146000.00, 'upcoming'),
('security-2026', 'Insurgency & Security Conference 2026', 'Building a Safer Nigeria', 'Critical conference addressing insurgency and security challenges facing Nigeria', '2026-03-19', '2026-03-20', 'online', 150000.00, 'upcoming'),
('smart-gov-2026', 'Smart Government Conference 2026', 'Digital Transformation in Governance', 'Explore the future of government services through technology and innovation', '2026-05-22', '2026-05-23', 'online', 259000.00, 'upcoming'),
('eco-climate-2026', 'Nigerian Eco Climate Conference 2026', 'Sustainable Development for Nigeria', 'Address environmental challenges and climate change impacts in Nigeria', '2026-08-20', '2026-08-21', 'online', 208000.00, 'upcoming'),
('business-dev-2026', 'Business Development Conference 2026', 'Accelerating Business Growth in Nigeria', 'Empower your business with cutting-edge strategies and insights', '2026-10-29', '2026-10-30', 'online', 175000.00, 'upcoming');

-- Insert default ebook prices
INSERT INTO ebooks (ebook_id, title, price, is_active) VALUES
('never-again', 'Never Again', 4500.00, TRUE),
('three-feet-tall', 'Three Feet Tall', 2500.00, TRUE),
('the-generations', 'The Generations', 1500.00, TRUE),
('the-good-nigerian', 'The Good Nigerian', 1500.00, TRUE);

-- Insert default site configuration
INSERT INTO site_config (config_key, config_value, config_type, description, is_public) VALUES
('site_name', 'Nigerland Consult Limited', 'string', 'Website name', TRUE),
('site_email', 'info@nigerlandconsult.com', 'string', 'Contact email', TRUE),
('site_phone', '+234 800 123 4567', 'string', 'Contact phone', TRUE),
('paystack_public_key', '', 'string', 'Paystack public key', FALSE),
('paystack_secret_key', '', 'string', 'Paystack secret key', FALSE),
('sendgrid_api_key', '', 'string', 'SendGrid API key', FALSE),
('enable_newsletter', 'true', 'boolean', 'Enable newsletter subscriptions', TRUE),
('maintenance_mode', 'false', 'boolean', 'Site maintenance mode', FALSE);
