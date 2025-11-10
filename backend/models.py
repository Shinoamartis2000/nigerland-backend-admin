from sqlalchemy import Column, Integer, String, Text, DECIMAL, DateTime, Enum as SQLEnum, JSON
from sqlalchemy.sql import func
from database import Base
import enum

class PaymentMethodEnum(str, enum.Enum):
    paystack = "paystack"
    bank_transfer = "bank_transfer"

class StatusEnum(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    confirmed = "confirmed"
    completed = "completed"

class ContactStatusEnum(str, enum.Enum):
    new = "new"
    read = "read"
    replied = "replied"

class SubscriberStatusEnum(str, enum.Enum):
    active = "active"
    inactive = "inactive"

class MedicationEnum(str, enum.Enum):
    yes = "yes"
    no = "no"

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(String(50), default="admin")
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    last_login = Column(DateTime)

class ConferenceRegistration(Base):
    __tablename__ = "conference_registrations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    reference = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    profession = Column(String(100), nullable=False)
    organization = Column(String(255))
    payment_method = Column(SQLEnum(PaymentMethodEnum), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), default="pending")
    payment_reference = Column(String(255))
    proof_of_payment = Column(String(500))
    paystack_reference = Column(String(255))
    paystack_status = Column(String(50))
    payment_gateway = Column(String(50))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class NewsletterSubscriber(Base):
    __tablename__ = "newsletter_subscribers"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    status = Column(String(20), default="active")
    subscribed_at = Column(DateTime, server_default=func.now())

class ContactSubmission(Base):
    __tablename__ = "contact_submissions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    subject = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), default="new")
    submitted_at = Column(DateTime, server_default=func.now())

class MoreLifeSession(Base):
    __tablename__ = "morelife_sessions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    reference = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    location = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    education_level = Column(String(100), nullable=False)
    challenges = Column(JSON)
    other_challenge = Column(Text)
    challenge_cause = Column(Text, nullable=False)
    challenge_duration = Column(String(100), nullable=False)
    trigger_incident = Column(Text)
    on_medication = Column(String(10), nullable=False)
    start_month = Column(String(50), nullable=False)
    session_type = Column(String(100), nullable=False)
    session_price = Column(DECIMAL(10, 2), nullable=False)
    payment_method = Column(String(50))
    paystack_reference = Column(String(255))
    payment_status = Column(String(20), default="pending")
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class TrainingRegistration(Base):
    __tablename__ = "training_registrations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    reference = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    profession = Column(String(100), nullable=False)
    organization = Column(String(255))
    position = Column(String(100))
    experience = Column(String(50))
    expectations = Column(Text)
    special_requirements = Column(Text)
    training_title = Column(String(255), nullable=False)
    training_id = Column(String(100), nullable=False)
    training_price = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, server_default=func.now())

class EbookPurchase(Base):
    __tablename__ = "ebook_purchases"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    reference = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    ebook_title = Column(String(255), nullable=False)
    ebook_id = Column(String(100), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), default="pending")
    payment_method = Column(String(50), default="paystack")
    paystack_reference = Column(String(255))
    payment_date = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())

class Announcement(Base):
    __tablename__ = "announcements"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String(255))
    is_published = Column(Integer, default=0)
    published_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class EbookCatalog(Base):
    __tablename__ = "ebook_catalog"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    ebook_id = Column(String(100), unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    author = Column(String(255))
    price = Column(DECIMAL(10, 2), nullable=False)
    cover_image_url = Column(String(500))
    file_url = Column(String(500))
    is_available = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class SiteConfig(Base):
    __tablename__ = "site_config"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String(100), unique=True, nullable=False)
    config_value = Column(Text)
    description = Column(String(255))
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class TeamMember(Base):
    __tablename__ = "team_members"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    position = Column(String(255), nullable=False)
    bio = Column(Text)
    photo_url = Column(String(500))
    display_order = Column(Integer, default=0)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Conference2026(Base):
    __tablename__ = "conferences_2026"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    date_start = Column(String(50), nullable=False)
    date_end = Column(String(50), nullable=False)
    price = Column(DECIMAL(10, 2))
    description = Column(Text)
    target_audience = Column(Text)
    icon = Column(String(100), default="fas fa-users")
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    icon = Column(String(100), default="fas fa-project-diagram")
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())