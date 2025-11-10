#!/usr/bin/env python3
"""
Script to populate team members, 2026 conferences, and projects
"""
from database import SessionLocal
from models import TeamMember, Conference2026, Project

def populate_data():
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("Populating New Data")
        print("=" * 60)
        
        # Add Team Members
        print("\n👥 Adding Team Members...")
        team_members = [
            {
                "name": "Kelechi Ngwaba",
                "position": "Executive Consultant",
                "bio": "Fellow of the Institute of Chartered Accountants of Nigeria, writer and Management consultant",
                "photo_url": "/app/Nigerland-consulate-main/images/team/kelechi-ngwaba.jpg",
                "display_order": 1,
                "is_active": 1
            },
            {
                "name": "Obinnaya C. Uruakpa",
                "position": "Director",
                "bio": "",
                "photo_url": "/app/Nigerland-consulate-main/images/team/obinnaya-uruakpa.jpg",
                "display_order": 2,
                "is_active": 1
            }
        ]
        
        for member_data in team_members:
            existing = db.query(TeamMember).filter(
                TeamMember.name == member_data["name"]
            ).first()
            
            if not existing:
                member = TeamMember(**member_data)
                db.add(member)
                print(f"  ✓ Added: {member_data['name']} - {member_data['position']}")
            else:
                print(f"  ℹ Already exists: {member_data['name']}")
        
        # Add 2026 Conferences
        print("\n🎤 Adding 2026 Conferences...")
        conferences = [
            {
                "title": "Tax Conference",
                "date_start": "January 15, 2026",
                "date_end": "January 16, 2026",
                "price": 146000,
                "description": "Understanding the New Tax Reforms",
                "target_audience": "Tax professionals, entrepreneurs, and business owners",
                "icon": "fas fa-calculator",
                "is_active": 1
            },
            {
                "title": "Insurgency & Security Conference",
                "date_start": "March 19, 2026",
                "date_end": "March 20, 2026",
                "price": None,
                "description": "Addressing security challenges and insurgency",
                "target_audience": "Governments at all levels, Armed forces, Security Agencies, Institutions",
                "icon": "fas fa-shield-alt",
                "is_active": 1
            },
            {
                "title": "Smart Government Conference",
                "date_start": "May 22, 2026",
                "date_end": "May 23, 2026",
                "price": 259000,
                "description": "Building intelligent and efficient governance systems",
                "target_audience": "Governments, public office seekers, public office holders, Administrators of public and private institutions",
                "icon": "fas fa-landmark",
                "is_active": 1
            },
            {
                "title": "Nigerian Eco Climate Conference",
                "date_start": "August 20, 2026",
                "date_end": "August 21, 2026",
                "price": 208000,
                "description": "Economic strategies and climate change mitigation",
                "target_audience": "Economic experts, financial analysts, advisers, economy drivers and entrepreneurs",
                "icon": "fas fa-leaf",
                "is_active": 1
            },
            {
                "title": "Business Development Conference",
                "date_start": "October 29, 2026",
                "date_end": "October 30, 2026",
                "price": None,
                "description": "Strategies for business growth and development",
                "target_audience": "Entrepreneurs, marketers, management experts, financial analysts, small business developers",
                "icon": "fas fa-briefcase",
                "is_active": 1
            }
        ]
        
        for conf_data in conferences:
            existing = db.query(Conference2026).filter(
                Conference2026.title == conf_data["title"]
            ).first()
            
            if not existing:
                conference = Conference2026(**conf_data)
                db.add(conference)
                price_str = f"₦{conf_data['price']:,.0f}" if conf_data['price'] else "TBD"
                print(f"  ✓ Added: {conf_data['title']} - {price_str}")
            else:
                print(f"  ℹ Already exists: {conf_data['title']}")
        
        # Add Projects
        print("\n📋 Adding Projects...")
        projects = [
            {
                "title": "Nigerland at 25",
                "description": "From October 2000 to Date, Nigerland has contributed immensely towards developing MEN and Creating Solutions. Nigerland hit 25 in October 2025 and the diverse family is set to celebrate her and her ideals. Prominent feature of this celebration is the humanitarian side which will be anchored by Nigerland books foundation.",
                "icon": "fas fa-birthday-cake",
                "is_active": 1
            },
            {
                "title": "Who's Who Series",
                "description": "National and state wide publications on who's who is a unique upcoming project for Nigerland.",
                "icon": "fas fa-users",
                "is_active": 1
            }
        ]
        
        for project_data in projects:
            existing = db.query(Project).filter(
                Project.title == project_data["title"]
            ).first()
            
            if not existing:
                project = Project(**project_data)
                db.add(project)
                print(f"  ✓ Added: {project_data['title']}")
            else:
                print(f"  ℹ Already exists: {project_data['title']}")
        
        db.commit()
        
        print("\n✅ All data populated successfully!")
        print(f"Total team members: {db.query(TeamMember).count()}")
        print(f"Total 2026 conferences: {db.query(Conference2026).count()}")
        print(f"Total projects: {db.query(Project).count()}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    populate_data()
