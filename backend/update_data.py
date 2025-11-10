#!/usr/bin/env python3
"""
Script to add 2026 conferences and update ebook catalog
"""
from database import SessionLocal
from models import EbookCatalog
from datetime import datetime

def update_database():
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("Updating Nigerland Database")
        print("=" * 60)
        
        # Add/Update Ebook Catalog with correct prices and PDFs
        ebooks_data = [
            {
                "ebook_id": "never-again",
                "title": "Never Again",
                "description": "Uses a hypothetical African country to call the world to order and justice.",
                "author": "Nigerland",
                "price": 4500,
                "cover_image_url": "images/books/never again.jpg",
                "file_url": "ebooks/never-again.pdf",
                "is_available": 1
            },
            {
                "ebook_id": "three-feet-tall",
                "title": "Three Feet Tall",
                "description": "Compares Nigeria's search for independence with the life of a growing child.",
                "author": "Nigerland",
                "price": 2500,
                "cover_image_url": "images/books/three feet tall.jpg",
                "file_url": "ebooks/three-feet-tall.pdf",
                "is_available": 1
            },
            {
                "ebook_id": "the-generations",
                "title": "The Generations",
                "description": "A story that fictionally chronicles landmark events in Nigeria from 1929 to 1999.",
                "author": "Nigerland",
                "price": 1500,
                "cover_image_url": "images/books/the generations.jpg",
                "file_url": "ebooks/the-generations.pdf",
                "is_available": 1
            },
            {
                "ebook_id": "the-good-nigerian",
                "title": "The Good Nigerian",
                "description": "Highlights virtues of honesty, obedience to laws, and productivity for national development.",
                "author": "Nigerland",
                "price": 1500,
                "cover_image_url": "images/books/the good nigerian.jpg",
                "file_url": "ebooks/the good nigerian.pdf",
                "is_available": 1
            },
            {
                "ebook_id": "nigerias-hero-vol1",
                "title": "Nigeria's Hero Vol 1",
                "description": "Inspiring stories of Nigerian heroes and their contributions.",
                "author": "Nigerland",
                "price": 1500,
                "cover_image_url": "images/books/salute to .jpg",
                "file_url": "ebooks/Nigeria's hero Vol 1.pdf",
                "is_available": 1
            },
            {
                "ebook_id": "nigerias-hero-vol2",
                "title": "Nigeria's Hero Vol 2",
                "description": "Continuing stories of Nigerian heroes and their legacies.",
                "author": "Nigerland",
                "price": 1500,
                "cover_image_url": "images/books/the tiger and lion.jpg",
                "file_url": "ebooks/Nigeria's hero Vol 2 .pdf",
                "is_available": 1
            },
            {
                "ebook_id": "yomi-thieves",
                "title": "Yomi and the Three Thieves",
                "description": "An educational story for children about honesty and courage.",
                "author": "Nigerland",
                "price": 1500,
                "cover_image_url": "images/books/yomi.jpg",
                "file_url": "ebooks/yomi n d three thieves (4).pdf",
                "is_available": 1
            },
            {
                "ebook_id": "the-quest",
                "title": "The Quest",
                "description": "A journey of discovery and self-realization.",
                "author": "Nigerland",
                "price": 1500,
                "cover_image_url": "images/books/the quest.jpg",
                "file_url": "ebooks/the-quest.pdf",
                "is_available": 1
            }
        ]
        
        print("\n📚 Updating Ebook Catalog...")
        for ebook_data in ebooks_data:
            existing = db.query(EbookCatalog).filter(
                EbookCatalog.ebook_id == ebook_data["ebook_id"]
            ).first()
            
            if existing:
                # Update existing
                for key, value in ebook_data.items():
                    if key != "ebook_id":
                        setattr(existing, key, value)
                print(f"  ✓ Updated: {ebook_data['title']} - ₦{ebook_data['price']}")
            else:
                # Create new
                new_ebook = EbookCatalog(**ebook_data)
                db.add(new_ebook)
                print(f"  ✓ Added: {ebook_data['title']} - ₦{ebook_data['price']}")
        
        db.commit()
        
        print("\n✅ Database update completed successfully!")
        print(f"Total ebooks in catalog: {db.query(EbookCatalog).count()}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_database()
