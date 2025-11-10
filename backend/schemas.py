from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime

# Admin Schemas
class AdminCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: str = "admin"

class AdminLogin(BaseModel):
    username: str
    password: str

class AdminResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: int
    created_at: datetime
    last_login: Optional[datetime]

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: AdminResponse

# Conference Registration Schemas
class ConferenceRegistrationResponse(BaseModel):
    id: int
    reference: str
    full_name: str
    email: str
    phone: str
    profession: str
    organization: Optional[str]
    payment_method: str
    amount: float
    status: str
    paystack_reference: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class ConferenceRegistrationUpdate(BaseModel):
    status: Optional[str] = None
    paystack_status: Optional[str] = None

# MoreLife Session Schemas
class MoreLifeSessionResponse(BaseModel):
    id: int
    reference: str
    full_name: str
    email: str
    phone: str
    location: str
    age: int
    education_level: str
    session_type: str
    session_price: float
    payment_status: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class MoreLifeSessionUpdate(BaseModel):
    status: Optional[str] = None
    payment_status: Optional[str] = None

# Training Registration Schemas
class TrainingRegistrationResponse(BaseModel):
    id: int
    reference: str
    full_name: str
    email: str
    phone: str
    profession: str
    organization: Optional[str]
    training_title: str
    training_price: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class TrainingRegistrationUpdate(BaseModel):
    status: Optional[str] = None

# Ebook Purchase Schemas
class EbookPurchaseResponse(BaseModel):
    id: int
    reference: str
    full_name: str
    email: str
    phone: str
    ebook_title: str
    amount: float
    status: str
    payment_method: str
    created_at: datetime

    class Config:
        from_attributes = True

class EbookPurchaseUpdate(BaseModel):
    status: Optional[str] = None

# Contact Submission Schemas
class ContactSubmissionResponse(BaseModel):
    id: int
    full_name: str
    email: str
    subject: str
    message: str
    status: str
    submitted_at: datetime

    class Config:
        from_attributes = True

class ContactSubmissionUpdate(BaseModel):
    status: Optional[str] = None

# Newsletter Subscriber Schemas
class NewsletterSubscriberResponse(BaseModel):
    id: int
    email: str
    status: str
    subscribed_at: datetime

    class Config:
        from_attributes = True

# Announcement Schemas
class AnnouncementCreate(BaseModel):
    title: str
    content: str
    author: Optional[str] = None
    is_published: int = 0

class AnnouncementUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None
    is_published: Optional[int] = None

class AnnouncementResponse(BaseModel):
    id: int
    title: str
    content: str
    author: Optional[str]
    is_published: int
    published_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Ebook Catalog Schemas
class EbookCatalogCreate(BaseModel):
    ebook_id: str
    title: str
    description: Optional[str] = None
    author: Optional[str] = None
    price: float
    cover_image_url: Optional[str] = None
    file_url: Optional[str] = None
    is_available: int = 1

class EbookCatalogUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    author: Optional[str] = None
    price: Optional[float] = None
    cover_image_url: Optional[str] = None
    file_url: Optional[str] = None
    is_available: Optional[int] = None

class EbookCatalogResponse(BaseModel):
    id: int
    ebook_id: str
    title: str
    description: Optional[str]
    author: Optional[str]
    price: float
    cover_image_url: Optional[str]
    file_url: Optional[str]
    is_available: int
    created_at: datetime

    class Config:
        from_attributes = True

# Site Config Schemas
class SiteConfigCreate(BaseModel):
    config_key: str
    config_value: Optional[str] = None
    description: Optional[str] = None

class SiteConfigUpdate(BaseModel):
    config_value: Optional[str] = None
    description: Optional[str] = None

class SiteConfigResponse(BaseModel):
    id: int
    config_key: str
    config_value: Optional[str]
    description: Optional[str]
    updated_at: datetime

    class Config:
        from_attributes = True

# Dashboard Stats
class DashboardStats(BaseModel):
    total_conferences: int
    total_trainings: int
    total_morelife: int
    total_ebooks: int
    total_contacts: int
    total_subscribers: int
    pending_payments: int
    total_revenue: float
    recent_registrations: List[Any]

# Email Schema
class EmailSend(BaseModel):
    to_email: str
    subject: str
    message: str

# Paystack Verification
class PaystackVerification(BaseModel):
    reference: str

# Team Member Schemas
class TeamMemberCreate(BaseModel):
    name: str
    position: str
    bio: Optional[str] = None
    photo_url: Optional[str] = None
    display_order: int = 0
    is_active: int = 1

class TeamMemberUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    bio: Optional[str] = None
    photo_url: Optional[str] = None
    display_order: Optional[int] = None
    is_active: Optional[int] = None

class TeamMemberResponse(BaseModel):
    id: int
    name: str
    position: str
    bio: Optional[str]
    photo_url: Optional[str]
    display_order: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True

# Conference 2026 Schemas
class Conference2026Create(BaseModel):
    title: str
    date_start: str
    date_end: str
    price: Optional[float] = None
    description: Optional[str] = None
    target_audience: Optional[str] = None
    icon: str = "fas fa-users"
    is_active: int = 1

class Conference2026Update(BaseModel):
    title: Optional[str] = None
    date_start: Optional[str] = None
    date_end: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    target_audience: Optional[str] = None
    icon: Optional[str] = None
    is_active: Optional[int] = None

class Conference2026Response(BaseModel):
    id: int
    title: str
    date_start: str
    date_end: str
    price: Optional[float]
    description: Optional[str]
    target_audience: Optional[str]
    icon: str
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True

# Project Schemas
class ProjectCreate(BaseModel):
    title: str
    description: str
    icon: str = "fas fa-project-diagram"
    is_active: int = 1

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    is_active: Optional[int] = None

class ProjectResponse(BaseModel):
    id: int
    title: str
    description: str
    icon: str
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True