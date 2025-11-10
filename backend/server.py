from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, desc
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import httpx
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import io
import pandas as pd
from typing import Optional, List

from database import get_db, engine, Base
from models import (
    Admin, ConferenceRegistration, NewsletterSubscriber, ContactSubmission,
    MoreLifeSession, TrainingRegistration, EbookPurchase, Announcement,
    EbookCatalog, SiteConfig, TeamMember, Conference2026, Project
)
from schemas import (
    AdminCreate, AdminLogin, Token, AdminResponse,
    ConferenceRegistrationResponse, ConferenceRegistrationUpdate,
    MoreLifeSessionResponse, MoreLifeSessionUpdate,
    TrainingRegistrationResponse, TrainingRegistrationUpdate,
    EbookPurchaseResponse, EbookPurchaseUpdate,
    ContactSubmissionResponse, ContactSubmissionUpdate,
    NewsletterSubscriberResponse,
    AnnouncementCreate, AnnouncementUpdate, AnnouncementResponse,
    EbookCatalogCreate, EbookCatalogUpdate, EbookCatalogResponse,
    SiteConfigCreate, SiteConfigUpdate, SiteConfigResponse,
    DashboardStats, EmailSend, PaystackVerification,
    TeamMemberCreate, TeamMemberUpdate, TeamMemberResponse,
    Conference2026Create, Conference2026Update, Conference2026Response,
    ProjectCreate, ProjectUpdate, ProjectResponse
)
from auth import get_password_hash, verify_password, create_access_token, get_current_user

load_dotenv()

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Nigerland Admin Panel API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api")

# ====================== AUTHENTICATION ======================

@api_router.post("/auth/register", response_model=AdminResponse)
async def register_admin(admin: AdminCreate, db: Session = Depends(get_db)):
    """Register a new admin user"""
    # Check if username or email already exists
    existing_admin = db.query(Admin).filter(
        or_(Admin.username == admin.username, Admin.email == admin.email)
    ).first()
    if existing_admin:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    hashed_password = get_password_hash(admin.password)
    db_admin = Admin(
        username=admin.username,
        email=admin.email,
        hashed_password=hashed_password,
        full_name=admin.full_name,
        role=admin.role
    )
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

@api_router.post("/auth/login", response_model=Token)
async def login(admin: AdminLogin, db: Session = Depends(get_db)):
    """Admin login"""
    db_admin = db.query(Admin).filter(Admin.username == admin.username).first()
    if not db_admin or not verify_password(admin.password, db_admin.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not db_admin.is_active:
        raise HTTPException(status_code=403, detail="Admin account is inactive")
    
    # Update last login
    db_admin.last_login = datetime.now()
    db.commit()
    
    access_token = create_access_token(data={"sub": db_admin.username})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_admin
    }

@api_router.get("/auth/me", response_model=AdminResponse)
async def get_me(current_user: Admin = Depends(get_current_user)):
    """Get current logged in admin"""
    return current_user

# ====================== DASHBOARD ======================

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics"""
    total_conferences = db.query(func.count(ConferenceRegistration.id)).scalar()
    total_trainings = db.query(func.count(TrainingRegistration.id)).scalar()
    total_morelife = db.query(func.count(MoreLifeSession.id)).scalar()
    total_ebooks = db.query(func.count(EbookPurchase.id)).scalar()
    total_contacts = db.query(func.count(ContactSubmission.id)).scalar()
    total_subscribers = db.query(func.count(NewsletterSubscriber.id)).scalar()
    
    pending_payments = db.query(func.count(ConferenceRegistration.id)).filter(
        ConferenceRegistration.status == "pending"
    ).scalar()
    
    # Calculate total revenue
    conf_revenue = db.query(func.sum(ConferenceRegistration.amount)).filter(
        ConferenceRegistration.status == "paid"
    ).scalar() or 0
    
    morelife_revenue = db.query(func.sum(MoreLifeSession.session_price)).filter(
        MoreLifeSession.payment_status == "paid"
    ).scalar() or 0
    
    ebook_revenue = db.query(func.sum(EbookPurchase.amount)).filter(
        EbookPurchase.status == "paid"
    ).scalar() or 0
    
    total_revenue = float(conf_revenue) + float(morelife_revenue) + float(ebook_revenue)
    
    # Recent registrations (last 5)
    recent_conferences = db.query(ConferenceRegistration).order_by(
        desc(ConferenceRegistration.created_at)
    ).limit(3).all()
    
    recent_trainings = db.query(TrainingRegistration).order_by(
        desc(TrainingRegistration.created_at)
    ).limit(2).all()
    
    recent_registrations = [
        {"type": "conference", "name": r.full_name, "email": r.email, "date": r.created_at}
        for r in recent_conferences
    ] + [
        {"type": "training", "name": r.full_name, "email": r.email, "date": r.created_at}
        for r in recent_trainings
    ]
    
    return {
        "total_conferences": total_conferences,
        "total_trainings": total_trainings,
        "total_morelife": total_morelife,
        "total_ebooks": total_ebooks,
        "total_contacts": total_contacts,
        "total_subscribers": total_subscribers,
        "pending_payments": pending_payments,
        "total_revenue": total_revenue,
        "recent_registrations": recent_registrations
    }

# ====================== CONFERENCE REGISTRATIONS ======================

@api_router.get("/conferences", response_model=List[ConferenceRegistrationResponse])
async def get_conferences(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all conference registrations"""
    query = db.query(ConferenceRegistration)
    
    if search:
        query = query.filter(
            or_(
                ConferenceRegistration.full_name.contains(search),
                ConferenceRegistration.email.contains(search),
                ConferenceRegistration.reference.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(ConferenceRegistration.status == status_filter)
    
    registrations = query.order_by(desc(ConferenceRegistration.created_at)).offset(skip).limit(limit).all()
    return registrations

@api_router.get("/conferences/{id}", response_model=ConferenceRegistrationResponse)
async def get_conference(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific conference registration"""
    registration = db.query(ConferenceRegistration).filter(ConferenceRegistration.id == id).first()
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")
    return registration

@api_router.patch("/conferences/{id}")
async def update_conference(
    id: int,
    update_data: ConferenceRegistrationUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update conference registration status"""
    registration = db.query(ConferenceRegistration).filter(ConferenceRegistration.id == id).first()
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")
    
    old_status = registration.status
    
    if update_data.status:
        registration.status = update_data.status
    if update_data.paystack_status:
        registration.paystack_status = update_data.paystack_status
    
    db.commit()
    db.refresh(registration)
    
    # Send confirmation email if status changed to paid
    if old_status != "paid" and registration.status == "paid":
        try:
            message = Mail(
                from_email=os.getenv("SENDER_EMAIL"),
                to_emails=registration.email,
                subject=f"Conference Registration Confirmed - {registration.reference}",
                html_content=f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #3498db;">Conference Registration Confirmed!</h2>
                        <p>Dear {registration.full_name},</p>
                        <p>We are pleased to confirm your registration for our conference.</p>
                        
                        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="margin-top: 0;">Registration Details:</h3>
                            <p><strong>Reference:</strong> {registration.reference}</p>
                            <p><strong>Amount Paid:</strong> ₦{float(registration.amount):,.2f}</p>
                            <p><strong>Profession:</strong> {registration.profession}</p>
                            {f'<p><strong>Organization:</strong> {registration.organization}</p>' if registration.organization else ''}
                        </div>
                        
                        <p>Further details about the conference will be sent to you closer to the event date.</p>
                        <p>If you have any questions, please don't hesitate to contact us.</p>
                        
                        <p style="margin-top: 30px;">Best regards,<br>
                        <strong>Nigerland Team</strong><br>
                        Developing Men, Ideas & Solutions</p>
                    </div>
                </body>
                </html>
                """
            )
            
            sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
            sg.send(message)
        except Exception as e:
            print(f"Failed to send confirmation email: {str(e)}")
    
    return {"message": "Registration updated successfully", "data": registration}

@api_router.get("/conferences/export/csv")
async def export_conferences_csv(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export conference registrations to CSV"""
    registrations = db.query(ConferenceRegistration).all()
    
    data = [{
        "Reference": r.reference,
        "Full Name": r.full_name,
        "Email": r.email,
        "Phone": r.phone,
        "Profession": r.profession,
        "Organization": r.organization,
        "Amount": float(r.amount),
        "Status": r.status,
        "Payment Method": r.payment_method,
        "Created At": r.created_at.strftime("%Y-%m-%d %H:%M:%S")
    } for r in registrations]
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=conference_registrations.csv"}
    )

# ====================== MORELIFE SESSIONS ======================

@api_router.get("/morelife", response_model=List[MoreLifeSessionResponse])
async def get_morelife_sessions(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all MoreLife sessions"""
    query = db.query(MoreLifeSession)
    
    if search:
        query = query.filter(
            or_(
                MoreLifeSession.full_name.contains(search),
                MoreLifeSession.email.contains(search),
                MoreLifeSession.reference.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(MoreLifeSession.status == status_filter)
    
    sessions = query.order_by(desc(MoreLifeSession.created_at)).offset(skip).limit(limit).all()
    return sessions

@api_router.get("/morelife/{id}")
async def get_morelife_session(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific MoreLife session"""
    session = db.query(MoreLifeSession).filter(MoreLifeSession.id == id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@api_router.patch("/morelife/{id}")
async def update_morelife_session(
    id: int,
    update_data: MoreLifeSessionUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update MoreLife session status"""
    session = db.query(MoreLifeSession).filter(MoreLifeSession.id == id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    old_payment_status = session.payment_status
    
    if update_data.status:
        session.status = update_data.status
    if update_data.payment_status:
        session.payment_status = update_data.payment_status
    
    db.commit()
    db.refresh(session)
    
    # Send confirmation email if payment status changed to paid
    if old_payment_status != "paid" and session.payment_status == "paid":
        try:
            message = Mail(
                from_email=os.getenv("SENDER_EMAIL"),
                to_emails=session.email,
                subject=f"MoreLife Session Confirmed - {session.reference}",
                html_content=f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #3498db;">MoreLife Session Confirmed!</h2>
                        <p>Dear {session.full_name},</p>
                        <p>We are pleased to confirm your MoreLife coaching session booking.</p>
                        
                        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="margin-top: 0;">Session Details:</h3>
                            <p><strong>Reference:</strong> {session.reference}</p>
                            <p><strong>Session Type:</strong> {session.session_type}</p>
                            <p><strong>Starting Month:</strong> {session.start_month}</p>
                            <p><strong>Amount Paid:</strong> ₦{float(session.session_price):,.2f}</p>
                        </div>
                        
                        <p>Our team will contact you within 48 hours to schedule your first session.</p>
                        <p>We look forward to supporting you on your personal development journey.</p>
                        
                        <p style="margin-top: 30px;">Best regards,<br>
                        <strong>Nigerland MoreLife Team</strong></p>
                    </div>
                </body>
                </html>
                """
            )
            
            sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
            sg.send(message)
        except Exception as e:
            print(f"Failed to send MoreLife confirmation email: {str(e)}")
    
    return {"message": "Session updated successfully", "data": session}

@api_router.get("/morelife/export/csv")
async def export_morelife_csv(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export MoreLife sessions to CSV"""
    sessions = db.query(MoreLifeSession).all()
    
    data = [{
        "Reference": s.reference,
        "Full Name": s.full_name,
        "Email": s.email,
        "Phone": s.phone,
        "Location": s.location,
        "Age": s.age,
        "Session Type": s.session_type,
        "Price": float(s.session_price),
        "Payment Status": s.payment_status,
        "Status": s.status,
        "Created At": s.created_at.strftime("%Y-%m-%d %H:%M:%S")
    } for s in sessions]
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=morelife_sessions.csv"}
    )

# ====================== TRAINING REGISTRATIONS ======================

@api_router.get("/trainings", response_model=List[TrainingRegistrationResponse])
async def get_training_registrations(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all training registrations"""
    query = db.query(TrainingRegistration)
    
    if search:
        query = query.filter(
            or_(
                TrainingRegistration.full_name.contains(search),
                TrainingRegistration.email.contains(search),
                TrainingRegistration.reference.contains(search)
            )
        )
    
    trainings = query.order_by(desc(TrainingRegistration.created_at)).offset(skip).limit(limit).all()
    return trainings

@api_router.get("/trainings/{id}")
async def get_training_registration(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific training registration"""
    training = db.query(TrainingRegistration).filter(TrainingRegistration.id == id).first()
    if not training:
        raise HTTPException(status_code=404, detail="Training registration not found")
    return training

@api_router.patch("/trainings/{id}")
async def update_training_registration(
    id: int,
    update_data: TrainingRegistrationUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update training registration status"""
    training = db.query(TrainingRegistration).filter(TrainingRegistration.id == id).first()
    if not training:
        raise HTTPException(status_code=404, detail="Training registration not found")
    
    old_status = training.status
    
    if update_data.status:
        training.status = update_data.status
    
    db.commit()
    db.refresh(training)
    
    # Send confirmation email if status changed to confirmed or completed
    if old_status != "confirmed" and training.status == "confirmed":
        try:
            message = Mail(
                from_email=os.getenv("SENDER_EMAIL"),
                to_emails=training.email,
                subject=f"Training Registration Confirmed - {training.reference}",
                html_content=f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #3498db;">Training Registration Confirmed!</h2>
                        <p>Dear {training.full_name},</p>
                        <p>We are pleased to confirm your registration for our training program.</p>
                        
                        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="margin-top: 0;">Training Details:</h3>
                            <p><strong>Training:</strong> {training.training_title}</p>
                            <p><strong>Reference:</strong> {training.reference}</p>
                            <p><strong>Profession:</strong> {training.profession}</p>
                            {f'<p><strong>Organization:</strong> {training.organization}</p>' if training.organization else ''}
                            <p><strong>Fee:</strong> ₦{float(training.training_price):,.2f}</p>
                        </div>
                        
                        <p>Further details including venue, schedule, and materials will be sent to you soon.</p>
                        <p>We look forward to seeing you at the training!</p>
                        
                        <p style="margin-top: 30px;">Best regards,<br>
                        <strong>Nigerland Training Team</strong></p>
                    </div>
                </body>
                </html>
                """
            )
            
            sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
            sg.send(message)
        except Exception as e:
            print(f"Failed to send training confirmation email: {str(e)}")
    
    return {"message": "Training registration updated successfully", "data": training}

@api_router.get("/trainings/export/csv")
async def export_trainings_csv(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export training registrations to CSV"""
    trainings = db.query(TrainingRegistration).all()
    
    data = [{
        "Reference": t.reference,
        "Full Name": t.full_name,
        "Email": t.email,
        "Phone": t.phone,
        "Profession": t.profession,
        "Training Title": t.training_title,
        "Price": float(t.training_price),
        "Status": t.status,
        "Created At": t.created_at.strftime("%Y-%m-%d %H:%M:%S")
    } for t in trainings]
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=training_registrations.csv"}
    )

# ====================== EBOOK PURCHASES ======================

@api_router.get("/ebooks/purchases", response_model=List[EbookPurchaseResponse])
async def get_ebook_purchases(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all ebook purchases"""
    query = db.query(EbookPurchase)
    
    if search:
        query = query.filter(
            or_(
                EbookPurchase.full_name.contains(search),
                EbookPurchase.email.contains(search),
                EbookPurchase.reference.contains(search)
            )
        )
    
    purchases = query.order_by(desc(EbookPurchase.created_at)).offset(skip).limit(limit).all()
    return purchases

@api_router.patch("/ebooks/purchases/{id}")
async def update_ebook_purchase(
    id: int,
    update_data: EbookPurchaseUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update ebook purchase status"""
    purchase = db.query(EbookPurchase).filter(EbookPurchase.id == id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="Ebook purchase not found")
    
    old_status = purchase.status
    
    if update_data.status:
        purchase.status = update_data.status
    
    db.commit()
    db.refresh(purchase)
    
    # Send ebook with confirmation email if status changed to paid
    if old_status != "paid" and purchase.status == "paid":
        try:
            # Get ebook details from catalog
            ebook = db.query(EbookCatalog).filter(EbookCatalog.ebook_id == purchase.ebook_id).first()
            
            ebook_download_link = f"https://nigerlandconsult.com/ebooks/download/{purchase.reference}"
            
            message = Mail(
                from_email=os.getenv("SENDER_EMAIL"),
                to_emails=purchase.email,
                subject=f"Your Ebook is Ready - {purchase.ebook_title}",
                html_content=f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #3498db;">Thank You for Your Purchase!</h2>
                        <p>Dear {purchase.full_name},</p>
                        <p>Your payment has been confirmed and your ebook is now ready for download.</p>
                        
                        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3 style="margin-top: 0;">Purchase Details:</h3>
                            <p><strong>Ebook:</strong> {purchase.ebook_title}</p>
                            <p><strong>Reference:</strong> {purchase.reference}</p>
                            <p><strong>Amount Paid:</strong> ₦{float(purchase.amount):,.2f}</p>
                        </div>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <p><strong>Download Instructions:</strong></p>
                            <p>Please contact us at {os.getenv("SENDER_EMAIL")} with your reference number to receive your ebook.</p>
                            <p style="font-size: 0.9em; color: #666;">We will send your ebook within 24 hours of confirmation.</p>
                        </div>
                        
                        <p>Thank you for supporting Nigerland!</p>
                        
                        <p style="margin-top: 30px;">Best regards,<br>
                        <strong>Nigerland Team</strong><br>
                        Developing Men, Ideas & Solutions</p>
                    </div>
                </body>
                </html>
                """
            )
            
            sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
            sg.send(message)
        except Exception as e:
            print(f"Failed to send ebook confirmation email: {str(e)}")
    
    return {"message": "Ebook purchase updated successfully", "data": purchase}

@api_router.get("/ebooks/purchases/export/csv")
async def export_ebook_purchases_csv(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export ebook purchases to CSV"""
    purchases = db.query(EbookPurchase).all()
    
    data = [{
        "Reference": p.reference,
        "Full Name": p.full_name,
        "Email": p.email,
        "Phone": p.phone,
        "Ebook Title": p.ebook_title,
        "Amount": float(p.amount),
        "Status": p.status,
        "Created At": p.created_at.strftime("%Y-%m-%d %H:%M:%S")
    } for p in purchases]
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ebook_purchases.csv"}
    )

# ====================== CONTACT SUBMISSIONS ======================

@api_router.get("/contacts", response_model=List[ContactSubmissionResponse])
async def get_contact_submissions(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all contact submissions"""
    query = db.query(ContactSubmission)
    
    if search:
        query = query.filter(
            or_(
                ContactSubmission.full_name.contains(search),
                ContactSubmission.email.contains(search),
                ContactSubmission.subject.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(ContactSubmission.status == status_filter)
    
    contacts = query.order_by(desc(ContactSubmission.submitted_at)).offset(skip).limit(limit).all()
    return contacts

@api_router.get("/contacts/{id}", response_model=ContactSubmissionResponse)
async def get_contact_submission(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific contact submission"""
    contact = db.query(ContactSubmission).filter(ContactSubmission.id == id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact submission not found")
    return contact

@api_router.patch("/contacts/{id}")
async def update_contact_submission(
    id: int,
    update_data: ContactSubmissionUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update contact submission status"""
    contact = db.query(ContactSubmission).filter(ContactSubmission.id == id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact submission not found")
    
    if update_data.status:
        contact.status = update_data.status
    
    db.commit()
    db.refresh(contact)
    return {"message": "Contact submission updated successfully", "data": contact}

# ====================== NEWSLETTER SUBSCRIBERS ======================

@api_router.get("/subscribers", response_model=List[NewsletterSubscriberResponse])
async def get_newsletter_subscribers(
    skip: int = 0,
    limit: int = 100,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all newsletter subscribers"""
    subscribers = db.query(NewsletterSubscriber).order_by(
        desc(NewsletterSubscriber.subscribed_at)
    ).offset(skip).limit(limit).all()
    return subscribers

@api_router.get("/subscribers/export/csv")
async def export_subscribers_csv(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export newsletter subscribers to CSV"""
    subscribers = db.query(NewsletterSubscriber).all()
    
    data = [{
        "Email": s.email,
        "Status": s.status,
        "Subscribed At": s.subscribed_at.strftime("%Y-%m-%d %H:%M:%S")
    } for s in subscribers]
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=newsletter_subscribers.csv"}
    )

# ====================== ANNOUNCEMENTS ======================

@api_router.post("/announcements", response_model=AnnouncementResponse)
async def create_announcement(
    announcement: AnnouncementCreate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new announcement"""
    db_announcement = Announcement(**announcement.dict())
    if announcement.is_published:
        db_announcement.published_at = datetime.now()
    db.add(db_announcement)
    db.commit()
    db.refresh(db_announcement)
    return db_announcement

@api_router.get("/announcements", response_model=List[AnnouncementResponse])
async def get_announcements(
    skip: int = 0,
    limit: int = 100,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all announcements"""
    announcements = db.query(Announcement).order_by(
        desc(Announcement.created_at)
    ).offset(skip).limit(limit).all()
    return announcements

@api_router.get("/announcements/{id}", response_model=AnnouncementResponse)
async def get_announcement(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific announcement"""
    announcement = db.query(Announcement).filter(Announcement.id == id).first()
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return announcement

@api_router.patch("/announcements/{id}", response_model=AnnouncementResponse)
async def update_announcement(
    id: int,
    update_data: AnnouncementUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an announcement"""
    announcement = db.query(Announcement).filter(Announcement.id == id).first()
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    
    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(announcement, key, value)
    
    if update_data.is_published and not announcement.published_at:
        announcement.published_at = datetime.now()
    
    db.commit()
    db.refresh(announcement)
    return announcement

@api_router.delete("/announcements/{id}")
async def delete_announcement(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an announcement"""
    announcement = db.query(Announcement).filter(Announcement.id == id).first()
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    
    db.delete(announcement)
    db.commit()
    return {"message": "Announcement deleted successfully"}

# ====================== EBOOK CATALOG ======================

@api_router.post("/ebooks/catalog", response_model=EbookCatalogResponse)
async def create_ebook(
    ebook: EbookCatalogCreate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new ebook to catalog"""
    db_ebook = EbookCatalog(**ebook.dict())
    db.add(db_ebook)
    db.commit()
    db.refresh(db_ebook)
    return db_ebook

@api_router.get("/ebooks/catalog", response_model=List[EbookCatalogResponse])
async def get_ebook_catalog(
    skip: int = 0,
    limit: int = 100,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all ebooks in catalog"""
    ebooks = db.query(EbookCatalog).order_by(
        desc(EbookCatalog.created_at)
    ).offset(skip).limit(limit).all()
    return ebooks

@api_router.get("/ebooks/catalog/{id}", response_model=EbookCatalogResponse)
async def get_ebook(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific ebook"""
    ebook = db.query(EbookCatalog).filter(EbookCatalog.id == id).first()
    if not ebook:
        raise HTTPException(status_code=404, detail="Ebook not found")
    return ebook

@api_router.patch("/ebooks/catalog/{id}", response_model=EbookCatalogResponse)
async def update_ebook(
    id: int,
    update_data: EbookCatalogUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an ebook"""
    ebook = db.query(EbookCatalog).filter(EbookCatalog.id == id).first()
    if not ebook:
        raise HTTPException(status_code=404, detail="Ebook not found")
    
    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(ebook, key, value)
    
    db.commit()
    db.refresh(ebook)
    return ebook

@api_router.delete("/ebooks/catalog/{id}")
async def delete_ebook(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an ebook"""
    ebook = db.query(EbookCatalog).filter(EbookCatalog.id == id).first()
    if not ebook:
        raise HTTPException(status_code=404, detail="Ebook not found")
    
    db.delete(ebook)
    db.commit()
    return {"message": "Ebook deleted successfully"}

# ====================== SITE CONFIGURATION ======================

@api_router.post("/config", response_model=SiteConfigResponse)
async def create_config(
    config: SiteConfigCreate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new site configuration"""
    db_config = SiteConfig(**config.dict())
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

@api_router.get("/config", response_model=List[SiteConfigResponse])
async def get_all_configs(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all site configurations"""
    configs = db.query(SiteConfig).all()
    return configs

@api_router.get("/config/{key}", response_model=SiteConfigResponse)
async def get_config(
    key: str,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific site configuration"""
    config = db.query(SiteConfig).filter(SiteConfig.config_key == key).first()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")
    return config

@api_router.patch("/config/{key}", response_model=SiteConfigResponse)
async def update_config(
    key: str,
    update_data: SiteConfigUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a site configuration"""
    config = db.query(SiteConfig).filter(SiteConfig.config_key == key).first()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")
    
    if update_data.config_value is not None:
        config.config_value = update_data.config_value
    if update_data.description is not None:
        config.description = update_data.description
    
    db.commit()
    db.refresh(config)
    return config

# ====================== EMAIL ======================

@api_router.post("/email/send")
async def send_email(
    email_data: EmailSend,
    current_user: Admin = Depends(get_current_user)
):
    """Send email using SendGrid"""
    try:
        message = Mail(
            from_email=os.getenv("SENDER_EMAIL"),
            to_emails=email_data.to_email,
            subject=email_data.subject,
            html_content=email_data.message
        )
        
        sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
        response = sg.send(message)
        
        return {
            "message": "Email sent successfully",
            "status_code": response.status_code
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

# ====================== PAYSTACK VERIFICATION ======================

@api_router.post("/payments/verify")
async def verify_payment(
    verification: PaystackVerification,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify Paystack payment"""
    try:
        async with httpx.AsyncClient() as client:
            headers = {
                "Authorization": f"Bearer {os.getenv('PAYSTACK_SECRET_KEY')}",
                "Content-Type": "application/json"
            }
            
            response = await client.get(
                f"{os.getenv('PAYSTACK_BASE_URL')}/transaction/verify/{verification.reference}",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data["status"] and data["data"]["status"] == "success":
                    # Update the corresponding registration
                    reference = verification.reference
                    
                    # Check conference registrations
                    conf = db.query(ConferenceRegistration).filter(
                        ConferenceRegistration.paystack_reference == reference
                    ).first()
                    if conf:
                        conf.status = "paid"
                        conf.paystack_status = "success"
                        db.commit()
                        return {"message": "Payment verified and updated", "type": "conference"}
                    
                    # Check morelife sessions
                    morelife = db.query(MoreLifeSession).filter(
                        MoreLifeSession.paystack_reference == reference
                    ).first()
                    if morelife:
                        morelife.payment_status = "paid"
                        db.commit()
                        return {"message": "Payment verified and updated", "type": "morelife"}
                    
                    # Check ebook purchases
                    ebook = db.query(EbookPurchase).filter(
                        EbookPurchase.paystack_reference == reference
                    ).first()
                    if ebook:
                        ebook.status = "paid"
                        db.commit()
                        return {"message": "Payment verified and updated", "type": "ebook"}
                    
                    return {"message": "Payment verified but no matching record found"}
                else:
                    return {"message": "Payment verification failed", "status": data["data"]["status"]}
            else:
                raise HTTPException(status_code=400, detail="Failed to verify payment")
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error verifying payment: {str(e)}")

# ====================== ADMINS MANAGEMENT ======================

@api_router.get("/admins", response_model=List[AdminResponse])
async def get_all_admins(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all admin users"""
    admins = db.query(Admin).all()
    return admins

@api_router.patch("/admins/{id}")
async def update_admin_status(
    id: int,
    is_active: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update admin active status"""
    admin = db.query(Admin).filter(Admin.id == id).first()
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    
    admin.is_active = is_active
    db.commit()
    return {"message": "Admin status updated successfully"}

# ====================== TEAM MEMBERS ======================

@api_router.post("/team", response_model=TeamMemberResponse)
async def create_team_member(
    member: TeamMemberCreate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new team member"""
    db_member = TeamMember(**member.dict())
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    return db_member

@api_router.get("/team", response_model=List[TeamMemberResponse])
async def get_team_members(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all team members"""
    members = db.query(TeamMember).order_by(TeamMember.display_order).all()
    return members

@api_router.get("/team/{id}", response_model=TeamMemberResponse)
async def get_team_member(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific team member"""
    member = db.query(TeamMember).filter(TeamMember.id == id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Team member not found")
    return member

@api_router.patch("/team/{id}", response_model=TeamMemberResponse)
async def update_team_member(
    id: int,
    update_data: TeamMemberUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a team member"""
    member = db.query(TeamMember).filter(TeamMember.id == id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Team member not found")
    
    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(member, key, value)
    
    db.commit()
    db.refresh(member)
    return member

@api_router.delete("/team/{id}")
async def delete_team_member(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a team member"""
    member = db.query(TeamMember).filter(TeamMember.id == id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Team member not found")
    
    db.delete(member)
    db.commit()
    return {"message": "Team member deleted successfully"}

# ====================== 2026 CONFERENCES ======================

@api_router.post("/conferences-2026", response_model=Conference2026Response)
async def create_conference_2026(
    conference: Conference2026Create,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new 2026 conference"""
    db_conference = Conference2026(**conference.dict())
    db.add(db_conference)
    db.commit()
    db.refresh(db_conference)
    return db_conference

@api_router.get("/conferences-2026", response_model=List[Conference2026Response])
async def get_conferences_2026(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all 2026 conferences"""
    conferences = db.query(Conference2026).order_by(Conference2026.created_at).all()
    return conferences

@api_router.get("/conferences-2026/{id}", response_model=Conference2026Response)
async def get_conference_2026(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific 2026 conference"""
    conference = db.query(Conference2026).filter(Conference2026.id == id).first()
    if not conference:
        raise HTTPException(status_code=404, detail="Conference not found")
    return conference

@api_router.patch("/conferences-2026/{id}", response_model=Conference2026Response)
async def update_conference_2026(
    id: int,
    update_data: Conference2026Update,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a 2026 conference"""
    conference = db.query(Conference2026).filter(Conference2026.id == id).first()
    if not conference:
        raise HTTPException(status_code=404, detail="Conference not found")
    
    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(conference, key, value)
    
    db.commit()
    db.refresh(conference)
    return conference

@api_router.delete("/conferences-2026/{id}")
async def delete_conference_2026(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a 2026 conference"""
    conference = db.query(Conference2026).filter(Conference2026.id == id).first()
    if not conference:
        raise HTTPException(status_code=404, detail="Conference not found")
    
    db.delete(conference)
    db.commit()
    return {"message": "Conference deleted successfully"}

# ====================== PROJECTS ======================

@api_router.post("/projects", response_model=ProjectResponse)
async def create_project(
    project: ProjectCreate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new project"""
    db_project = Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@api_router.get("/projects", response_model=List[ProjectResponse])
async def get_projects(
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all projects"""
    projects = db.query(Project).order_by(Project.created_at).all()
    return projects

@api_router.get("/projects/{id}", response_model=ProjectResponse)
async def get_project(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific project"""
    project = db.query(Project).filter(Project.id == id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@api_router.patch("/projects/{id}", response_model=ProjectResponse)
async def update_project(
    id: int,
    update_data: ProjectUpdate,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a project"""
    project = db.query(Project).filter(Project.id == id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_dict = update_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(project, key, value)
    
    db.commit()
    db.refresh(project)
    return project

@api_router.delete("/projects/{id}")
async def delete_project(
    id: int,
    current_user: Admin = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a project"""
    project = db.query(Project).filter(Project.id == id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db.delete(project)
    db.commit()
    return {"message": "Project deleted successfully"}

# Include router
app.include_router(api_router)

@app.get("/")
async def root():
    return {"message": "Nigerland Admin Panel API is running"}
