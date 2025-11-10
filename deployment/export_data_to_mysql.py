#!/usr/bin/env python3
"""
Export MongoDB data to MySQL-compatible SQL INSERT statements
For deployment to fasthost.co.uk
"""

import os
import json
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'test_database')

async def export_data():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    output_file = '/app/deployment/exported_data.sql'
    
    with open(output_file, 'w') as f:
        f.write("-- Exported Data from MongoDB to MySQL\n")
        f.write(f"-- Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-- Use this file to import data into your fasthost.co.uk MySQL database\n\n")
        f.write("USE nigerland_conference;\n\n")
        
        # Export Newsletter Subscribers
        f.write("-- Newsletter Subscribers\n")
        subscribers = await db.newsletter_subscribers.find().to_list(length=None)
        if subscribers:
            for sub in subscribers:
                email = sub.get('email', '').replace("'", "\\'")
                status = sub.get('status', 'active')
                subscribed_at = sub.get('subscribed_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"INSERT INTO newsletter_subscribers (email, status, subscribed_at) VALUES ('{email}', '{status}', '{subscribed_at}');\n")
            f.write(f"\n-- Exported {len(subscribers)} newsletter subscribers\n\n")
        
        # Export Contact Submissions
        f.write("-- Contact Submissions\n")
        contacts = await db.contact_submissions.find().to_list(length=None)
        if contacts:
            for contact in contacts:
                full_name = contact.get('full_name', '').replace("'", "\\'")
                email = contact.get('email', '').replace("'", "\\'")
                phone = contact.get('phone', '').replace("'", "\\'")
                subject = contact.get('subject', '').replace("'", "\\'")
                message = contact.get('message', '').replace("'", "\\'")
                status = contact.get('status', 'new')
                submitted_at = contact.get('submitted_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"INSERT INTO contact_submissions (full_name, email, phone, subject, message, status, submitted_at) VALUES ('{full_name}', '{email}', '{phone}', '{subject}', '{message}', '{status}', '{submitted_at}');\n")
            f.write(f"\n-- Exported {len(contacts)} contact submissions\n\n")
        
        # Export Conference Registrations
        f.write("-- Conference Registrations\n")
        registrations = await db.conference_registrations.find().to_list(length=None)
        if registrations:
            for reg in registrations:
                reference = reg.get('reference', '').replace("'", "\\'")
                full_name = reg.get('full_name', '').replace("'", "\\'")
                email = reg.get('email', '').replace("'", "\\'")
                phone = reg.get('phone', '').replace("'", "\\'")
                profession = reg.get('profession', '').replace("'", "\\'")
                organization = reg.get('organization', '').replace("'", "\\'")
                payment_method = reg.get('payment_method', 'bank_transfer')
                amount = reg.get('amount', 0)
                status = reg.get('status', 'pending')
                created_at = reg.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                
                f.write(f"INSERT INTO conference_registrations (reference, full_name, email, phone, profession, organization, payment_method, amount, status, created_at) VALUES ('{reference}', '{full_name}', '{email}', '{phone}', '{profession}', '{organization}', '{payment_method}', {amount}, '{status}', '{created_at}');\n")
            f.write(f"\n-- Exported {len(registrations)} conference registrations\n\n")
        
        # Export Team Members
        f.write("-- Team Members\n")
        team_members = await db.team_members.find().to_list(length=None)
        if team_members:
            for member in team_members:
                member_id = member.get('member_id', '').replace("'", "\\'")
                name = member.get('name', '').replace("'", "\\'")
                position = member.get('position', '').replace("'", "\\'")
                bio = member.get('bio', '').replace("'", "\\'") if member.get('bio') else ''
                photo_url = member.get('photo_url', '').replace("'", "\\'") if member.get('photo_url') else ''
                is_active = 1 if member.get('is_active', True) else 0
                created_at = member.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                
                f.write(f"INSERT INTO team_members (member_id, name, position, bio, photo_url, is_active, created_at) VALUES ('{member_id}', '{name}', '{position}', '{bio}', '{photo_url}', {is_active}, '{created_at}');\n")
            f.write(f"\n-- Exported {len(team_members)} team members\n\n")
        
        # Export Projects
        f.write("-- Projects\n")
        projects = await db.projects.find().to_list(length=None)
        if projects:
            for project in projects:
                project_id = project.get('project_id', '').replace("'", "\\'")
                title = project.get('title', '').replace("'", "\\'")
                description = project.get('description', '').replace("'", "\\'") if project.get('description') else ''
                status = project.get('status', 'in_progress')
                is_featured = 1 if project.get('is_featured', False) else 0
                created_at = project.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                
                f.write(f"INSERT INTO projects (project_id, title, description, status, is_featured, created_at) VALUES ('{project_id}', '{title}', '{description}', '{status}', {is_featured}, '{created_at}');\n")
            f.write(f"\n-- Exported {len(projects)} projects\n\n")
        
        # Export Payments
        f.write("-- Payments\n")
        payments = await db.payments.find().to_list(length=None)
        if payments:
            for payment in payments:
                reference = payment.get('reference', '').replace("'", "\\'")
                payment_type = payment.get('type', 'conference')
                item_id = payment.get('item_id', '').replace("'", "\\'")
                amount = payment.get('amount', 0)
                status = payment.get('status', 'pending')
                payment_method = payment.get('payment_method', 'bank_transfer')
                customer_email = payment.get('customer_email', '').replace("'", "\\'")
                customer_name = payment.get('customer_name', '').replace("'", "\\'") if payment.get('customer_name') else ''
                created_at = payment.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                
                f.write(f"INSERT INTO payments (reference, type, item_id, amount, status, payment_method, customer_email, customer_name, created_at) VALUES ('{reference}', '{payment_type}', '{item_id}', {amount}, '{status}', '{payment_method}', '{customer_email}', '{customer_name}', '{created_at}');\n")
            f.write(f"\n-- Exported {len(payments)} payments\n\n")
        
        # Export MoreLife Sessions
        f.write("-- MoreLife Sessions\n")
        morelife = await db.morelife_registrations.find().to_list(length=None)
        if morelife:
            for session in morelife:
                reference = session.get('reference', '').replace("'", "\\'")
                full_name = session.get('full_name', '').replace("'", "\\'")
                email = session.get('email', '').replace("'", "\\'")
                phone = session.get('phone', '').replace("'", "\\'")
                location = session.get('location', '').replace("'", "\\'")
                age = session.get('age', 0)
                education_level = session.get('education', '').replace("'", "\\'")
                session_type = session.get('session_type', '').replace("'", "\\'")
                session_price = session.get('session_price', 0)
                payment_method = session.get('payment_method', 'bank_transfer')
                status = session.get('status', 'pending')
                created_at = session.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')
                
                f.write(f"INSERT INTO morelife_sessions (reference, full_name, email, phone, location, age, education_level, session_type, session_price, payment_method, status, created_at) VALUES ('{reference}', '{full_name}', '{email}', '{phone}', '{location}', {age}, '{education_level}', '{session_type}', {session_price}, '{payment_method}', '{status}', '{created_at}');\n")
            f.write(f"\n-- Exported {len(morelife)} MoreLife sessions\n\n")
        
        f.write("\n-- Export completed successfully!\n")
    
    print(f"✅ Data exported to: {output_file}")
    print("You can now import this file into your MySQL database on fasthost.co.uk")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(export_data())
