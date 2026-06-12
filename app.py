import os
import urllib.request
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import pymysql
import pymysql.cursors
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image as PILImage, ImageDraw

app = Flask(__name__)
app.secret_key = 'homehunt_super_secret_key_for_session'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database configuration helper
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'subash05',
    'database': 'rental_house',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Seeding Logic and Fallback Image Drawer
def create_placeholder_image(filename, title):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        return
    try:
        # Generate clean minimalist placeholder using PIL
        img = PILImage.new('RGB', (800, 500), color=(15, 23, 42))
        draw = ImageDraw.Draw(img)
        # Draw some decorative abstract shapes to make it look nicer than a plain box
        draw.rectangle([20, 20, 780, 480], outline=(37, 99, 235), width=3)
        draw.line([20, 250, 780, 250], fill=(30, 41, 59), width=2)
        # Draw placeholder text
        draw.text((80, 180), title, fill=(255, 255, 255))
        draw.text((80, 280), "HomeHunt Rental House Catalog", fill=(100, 116, 139))
        img.save(filepath)
        print(f"Generated fallback placeholder: {filename}")
    except Exception as e:
        print(f"Error drawing image {filename}: {e}")

def download_or_generate_image(filename, url, title):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        return
    try:
        # Try downloading the Unsplash image
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=5) as response, open(filepath, 'wb') as out_file:
            out_file.write(response.read())
        print(f"Downloaded seed image: {filename}")
    except Exception as e:
        print(f"Failed to download {filename} ({e}). Generating fallback image.")
        create_placeholder_image(filename, title)

def seed_database_if_empty():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if houses exist
        cursor.execute("SELECT COUNT(*) as count FROM houses")
        result = cursor.fetchone()
        if result['count'] > 0:
            conn.close()
            return # Already seeded
            
        print("Database is empty. Initiating 15-house seeding workflow...")

        # 15 Seed Properties definition
        seed_houses = [
            {
                "title": "Luxury 3 BHK Villa with Private Garden",
                "location": "Salem",
                "price": 35000.00,
                "bedrooms": 3,
                "bathrooms": 3,
                "house_type": "Villa",
                "area_sqft": 2400,
                "description": "This premium 3 BHK independent villa is situated in Hasthampatti, Salem. Features a beautiful private garden, modern modular kitchen, spacious balcony, private car parking garage, and round-the-clock water supply. Peaceful residential area suitable for families.",
                "amenities": "WiFi, Car Parking, Power Backup, Modular Kitchen, Balcony, Water Supply",
                "image": "seed_house_1.jpg",
                "gallery_images": "seed_gallery_1_a.jpg,seed_gallery_1_b.jpg",
                "url": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Modern 2 BHK Apartment near IT Corridor",
                "location": "Chennai",
                "price": 22000.00,
                "bedrooms": 2,
                "bathrooms": 2,
                "house_type": "Apartment",
                "area_sqft": 1150,
                "description": "High-quality 2 BHK flat located in Sholinganallur, OMR, Chennai. Close proximity to major tech hubs. Fully secure building with 24/7 security, power backup, gymnasium access, lift, and covered parking slot.",
                "amenities": "WiFi, Car Parking, Gymnasium, Power Backup, 24/7 Security, Air Conditioning",
                "image": "seed_house_2.jpg",
                "gallery_images": "seed_gallery_2_a.jpg,seed_gallery_2_b.jpg",
                "url": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1502672023488-70e25813eb80?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1484154218962-a197022b5858?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Compact 1 BHK Studio for Working Professionals",
                "location": "Coimbatore",
                "price": 9500.00,
                "bedrooms": 1,
                "bathrooms": 1,
                "house_type": "Studio",
                "area_sqft": 550,
                "description": "Comfortable and fully-functional studio flat in Gandhipuram, Coimbatore. Ideal for singles or working professionals. Comes with high-speed internet capability, parking, geyser, and air conditioning.",
                "amenities": "WiFi, Car Parking, Air Conditioning, Geyser, Water Supply",
                "image": "seed_house_3.jpg",
                "gallery_images": "seed_gallery_3_a.jpg",
                "url": "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1536376072261-38c75010e6c9?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Spacious 3 BHK Independent House",
                "location": "Erode",
                "price": 16000.00,
                "bedrooms": 3,
                "bathrooms": 2,
                "house_type": "Independent House",
                "area_sqft": 1700,
                "description": "Lovely 3 BHK independent house for rent in Perundurai, Erode. The property is well-ventilated, has a spacious balcony, independent water borewell, large veranda, and parking space for multiple vehicles.",
                "amenities": "Car Parking, Balcony, Water Supply, Power Backup",
                "image": "seed_house_4.jpg",
                "gallery_images": "seed_gallery_4_a.jpg,seed_gallery_4_b.jpg",
                "url": "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1580587771525-78b9dba3b914?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1568605114967-8130f3a36994?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Traditional 2 BHK Independent Villa",
                "location": "Madurai",
                "price": 18500.00,
                "bedrooms": 2,
                "bathrooms": 2,
                "house_type": "Villa",
                "area_sqft": 1400,
                "description": "Beautiful independent villa with traditional aesthetics located in Anna Nagar, Madurai. Close to schools and hospitals. Comes with covered car parking, modular kitchen setup, geyser, and compound wall safety.",
                "amenities": "Car Parking, Modular Kitchen, Balcony, Geyser, Water Supply",
                "image": "seed_house_5.jpg",
                "gallery_images": "seed_gallery_5_a.jpg",
                "url": "https://images.unsplash.com/photo-1512917774080-9991f1c4c750?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1605276374104-dee2a0ed3cd6?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "High-Rise 3 BHK Luxury Apartment",
                "location": "Chennai",
                "price": 48000.00,
                "bedrooms": 3,
                "bathrooms": 3,
                "house_type": "Apartment",
                "area_sqft": 1900,
                "description": "Stunning 3 BHK apartment in a luxury gated community on ECR, Chennai. Spectacular ocean breezes, state-of-the-art modular kitchen, swimming pool, private gymnasium, power backup, and top-tier security surveillance.",
                "amenities": "WiFi, Car Parking, Swimming Pool, Gymnasium, Power Backup, 24/7 Security, Air Conditioning, Modular Kitchen, Balcony",
                "image": "seed_house_6.jpg",
                "gallery_images": "seed_gallery_6_a.jpg,seed_gallery_6_b.jpg",
                "url": "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Premium Penthouse with Scenic View",
                "location": "Coimbatore",
                "price": 55000.00,
                "bedrooms": 4,
                "bathrooms": 4,
                "house_type": "Apartment",
                "area_sqft": 3100,
                "description": "Exquisite 4 BHK duplex penthouse flat in Saravanampatti, Coimbatore. Private open terrace with gorgeous views of the Western Ghats. Complete wooden flooring, modular setup, centralized AC, and swimming pool access.",
                "amenities": "WiFi, Car Parking, Swimming Pool, Gymnasium, Power Backup, 24/7 Security, Air Conditioning, Modular Kitchen, Balcony, Geyser, Water Supply",
                "image": "seed_house_7.jpg",
                "gallery_images": "seed_gallery_7_a.jpg,seed_gallery_7_b.jpg",
                "url": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1502672023488-70e25813eb80?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Cozy Single Room Studio Apartment",
                "location": "Salem",
                "price": 6500.00,
                "bedrooms": 1,
                "bathrooms": 1,
                "house_type": "Studio",
                "area_sqft": 450,
                "description": "Charming, low-cost studio room for rent near Salem Junction. Perfect base for students or travelers. Compact utility kitchen space, clean attachments, and continuous water availability.",
                "amenities": "Water Supply, Power Backup",
                "image": "seed_house_8.jpg",
                "gallery_images": "seed_gallery_8_a.jpg",
                "url": "https://images.unsplash.com/photo-1536376072261-38c75010e6c9?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Elegant 3 BHK Independent House",
                "location": "Trichy",
                "price": 21000.00,
                "bedrooms": 3,
                "bathrooms": 3,
                "house_type": "Independent House",
                "area_sqft": 1800,
                "description": "Spacious double-story 3 BHK independent house in Cantonment, Trichy. Prime location, quiet colony. Dedicated study room, portico parking for SUV, safety grills, and excellent water facility.",
                "amenities": "Car Parking, Balcony, Geyser, Water Supply, Power Backup",
                "image": "seed_house_9.jpg",
                "gallery_images": "seed_gallery_9_a.jpg,seed_gallery_9_b.jpg",
                "url": "https://images.unsplash.com/photo-1580587771525-78b9dba3b914?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1568605114967-8130f3a36994?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Semi-Furnished 2 BHK Flat with Balcony",
                "location": "Tiruppur",
                "price": 12500.00,
                "bedrooms": 2,
                "bathrooms": 2,
                "house_type": "Apartment",
                "area_sqft": 1100,
                "description": "Conveniently located 2 BHK apartment near Khaderpet, Tiruppur. Easily accessible to factories and offices. Gated compound with security guards, active lifts, and a pleasant breezy balcony.",
                "amenities": "Car Parking, 24/7 Security, Balcony, Water Supply",
                "image": "seed_house_10.jpg",
                "gallery_images": "seed_gallery_10_a.jpg",
                "url": "https://images.unsplash.com/photo-1502672023488-70e25813eb80?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Modern Duplex Villa with Portico",
                "location": "Coimbatore",
                "price": 38000.00,
                "bedrooms": 3,
                "bathrooms": 3,
                "house_type": "Villa",
                "area_sqft": 2150,
                "description": "Newly constructed premium 3 BHK duplex villa in Peelamedu, Coimbatore. Features an expansive open terrace, portico, imported modular kitchen fitments, solar water heating, and excellent connectivity.",
                "amenities": "WiFi, Car Parking, Power Backup, 24/7 Security, Modular Kitchen, Balcony, Geyser, Water Supply",
                "image": "seed_house_11.jpg",
                "gallery_images": "seed_gallery_11_a.jpg,seed_gallery_11_b.jpg",
                "url": "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Affordable 2 BHK Independent House",
                "location": "Erode",
                "price": 10500.00,
                "bedrooms": 2,
                "bathrooms": 1,
                "house_type": "Independent House",
                "area_sqft": 950,
                "description": "Highly affordable 2 BHK house located on a quiet street in Gobichettipalayam, Erode. Clean interiors, good ventilation, overhead water tank, and street-side parking for two-wheelers.",
                "amenities": "Water Supply, Power Backup",
                "image": "seed_house_12.jpg",
                "gallery_images": "seed_gallery_12_a.jpg",
                "url": "https://images.unsplash.com/photo-1568605114967-8130f3a36994?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1580587771525-78b9dba3b914?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Executive 1 BHK Apartment in City Center",
                "location": "Chennai",
                "price": 17000.00,
                "bedrooms": 1,
                "bathrooms": 1,
                "house_type": "Apartment",
                "area_sqft": 750,
                "description": "Modern 1 BHK flat located in T. Nagar, Chennai. Premium location, walking distance to shopping areas and metro stations. Furnished with wardobes, AC, and high-speed fiber internet connection.",
                "amenities": "WiFi, Car Parking, 24/7 Security, Air Conditioning, Modular Kitchen, Water Supply",
                "image": "seed_house_13.jpg",
                "gallery_images": "seed_gallery_13_a.jpg",
                "url": "https://images.unsplash.com/photo-1484154218962-a197022b5858?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Heritage Villa near Meenakshi Temple",
                "location": "Madurai",
                "price": 28000.00,
                "bedrooms": 3,
                "bathrooms": 2,
                "house_type": "Villa",
                "area_sqft": 2200,
                "description": "Gorgeous 3 BHK heritage villa with traditional architecture accents. Located close to the Meenakshi Amman Temple, Madurai. Massive living area, private open courtyard, safety cameras, and parking.",
                "amenities": "Car Parking, 24/7 Security, Modular Kitchen, Balcony, Geyser, Water Supply",
                "image": "seed_house_14.jpg",
                "gallery_images": "seed_gallery_14_a.jpg,seed_gallery_14_b.jpg",
                "url": "https://images.unsplash.com/photo-1605276374104-dee2a0ed3cd6?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1512917774080-9991f1c4c750?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1568605114967-8130f3a36994?auto=format&fit=crop&w=800&q=80"
                ]
            },
            {
                "title": "Charming Studio Apartment with Wifi",
                "location": "Trichy",
                "price": 8500.00,
                "bedrooms": 1,
                "bathrooms": 1,
                "house_type": "Studio",
                "area_sqft": 500,
                "description": "Lovely studio flat located in Thillai Nagar, Trichy. Features modern styling, high-speed WiFi setup, modular kitchen drawer set, private bathroom, and safe parking area.",
                "amenities": "WiFi, Car Parking, Modular Kitchen, Water Supply, Power Backup",
                "image": "seed_house_15.jpg",
                "gallery_images": "seed_gallery_15_a.jpg",
                "url": "https://images.unsplash.com/photo-1493809842364-78817add7ffb?auto=format&fit=crop&w=800&q=80",
                "gal_urls": [
                    "https://images.unsplash.com/photo-1536376072261-38c75010e6c9?auto=format&fit=crop&w=800&q=80"
                ]
            }
        ]

        # Insert houses loop
        for h in seed_houses:
            # Download/generate main image
            download_or_generate_image(h['image'], h['url'], h['title'])
            
            # Download/generate gallery images
            gallery_filenames = []
            if 'gal_urls' in h:
                for idx, g_url in enumerate(h['gal_urls']):
                    g_filename = f"{os.path.splitext(h['image'])[0]}_gal_{idx}.jpg"
                    download_or_generate_image(g_filename, g_url, f"{h['title']} Detail {idx+1}")
                    gallery_filenames.append(g_filename)
            h['gallery_images'] = ",".join(gallery_filenames)

            # Insert DB record
            sql = """
                INSERT INTO houses (title, location, price, bedrooms, bathrooms, house_type, area_sqft, description, amenities, image, gallery_images)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (
                h['title'], h['location'], h['price'], h['bedrooms'], h['bathrooms'], 
                h['house_type'], h['area_sqft'], h['description'], h['amenities'], 
                h['image'], h['gallery_images']
            ))

        conn.commit()
        print("Success: 15 houses successfully seeded!")
        conn.close()
    except Exception as e:
        print(f"Error seeding database: {e}")

# Call database check and auto seed at startup
seed_database_if_empty()

# ----------------- USER ROUTING -----------------

@app.route('/')
def index():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get all houses
        cursor.execute("SELECT * FROM houses ORDER BY id DESC")
        all_houses = cursor.fetchall()
        
        # Get 3 featured properties (We will highlight the 3 highest priced houses as 'Featured')
        cursor.execute("SELECT * FROM houses ORDER BY price DESC LIMIT 3")
        featured_houses = cursor.fetchall()
        featured_ids = [fh['id'] for fh in featured_houses]
        
        conn.close()
        return render_template(
            'index.html', 
            all_houses=all_houses, 
            featured_houses=featured_houses,
            featured_ids=featured_ids,
            active_page='home'
        )
    except Exception as e:
        flash(f"Error loading property list: {e}", "danger")
        return render_template('index.html', all_houses=[], featured_houses=[], featured_ids=[], active_page='home')

@app.route('/house/<int:house_id>')
def house_details(house_id):
    # Restrict details view to logged-in users
    if not session.get('user_logged_in'):
        flash("You must sign up or log in to view property details!", "warning")
        return redirect(url_for('login', next=request.path))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM houses WHERE id = %s", (house_id,))
        house = cursor.fetchone()
        conn.close()
        
        if not house:
            flash("The requested rental property could not be found.", "error")
            return redirect(url_for('index'))
            
        # Parse extra gallery images
        extra_images = []
        if house['gallery_images']:
            extra_images = [img.strip() for img in house['gallery_images'].split(',') if img.strip()]
            
        # Parse amenities
        amenities_list = []
        if house['amenities']:
            amenities_list = [am.strip() for am in house['amenities'].split(',') if am.strip()]

        # Generate realistic owners based on ID
        owners = [
            ("Subash", "+91 98765 43210"),
            ("Vijay Kumar", "+91 87654 32109"),
            ("Rajesh Pillai", "+91 76543 21098"),
            ("Karthikeyan", "+91 91234 56789"),
            ("Suresh Chawla", "+91 93456 78901")
        ]
        owner_name, owner_phone = owners[house_id % len(owners)]

        return render_template(
            'house_details.html',
            house=house,
            extra_images=extra_images,
            amenities_list=amenities_list,
            owner_name=owner_name,
            owner_phone=owner_phone
        )
    except Exception as e:
        flash(f"Error loading house details: {e}", "danger")
        return redirect(url_for('index'))

@app.route('/house/<int:house_id>/enquiry', methods=['POST'])
def submit_enquiry(house_id):
    try:
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        message = request.form.get('message')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        sql = """
            INSERT INTO enquiries (house_id, name, email, phone, message)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (house_id, name, email, phone, message))
        conn.commit()
        conn.close()
        
        flash("Your enquiry has been sent successfully to the owner! They will contact you shortly.", "success")
    except Exception as e:
        flash(f"Failed to submit enquiry: {e}", "danger")
        
    return redirect(url_for('house_details', house_id=house_id))

@app.route('/about')
def about():
    return render_template('about.html', active_page='about')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            email = request.form.get('email')
            phone = request.form.get('phone')
            message = request.form.get('message')
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # house_id is NULL for general messages
            sql = """
                INSERT INTO enquiries (house_id, name, email, phone, message)
                VALUES (NULL, %s, %s, %s, %s)
            """
            cursor.execute(sql, (name, email, phone, message))
            conn.commit()
            conn.close()
            
            flash("Thank you for contacting us! Your message has been stored in our system, and our support team will respond shortly.", "success")
        except Exception as e:
            flash(f"Failed to send contact message: {e}", "danger")
        return redirect(url_for('contact'))
        
    return render_template('contact.html', active_page='contact')

# ----------------- USER AUTH ROUTING -----------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('user_logged_in'):
        return redirect(url_for('index'))
        
    next_url = request.args.get('next') or url_for('index')
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if email already registered
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                flash("This email address is already registered. Please login instead.", "error")
                conn.close()
                return redirect(url_for('register', next=next_url))
                
            # Hash password and insert
            hashed_password = generate_password_hash(password)
            sql = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
            cursor.execute(sql, (name, email, hashed_password))
            conn.commit()
            
            # Fetch user to log in automatically
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            conn.close()
            
            # Save user session
            session['user_logged_in'] = True
            session['user_id'] = user['id']
            session['user_email'] = user['email']
            session['user_name'] = user['name']
            
            flash("Account successfully created! Welcome to HomeHunt.", "success")
            return redirect(next_url)
        except Exception as e:
            flash(f"Registration failed: {e}", "danger")
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_logged_in'):
        return redirect(url_for('index'))
        
    next_url = request.args.get('next') or url_for('index')
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            conn.close()
            
            if user and check_password_hash(user['password'], password):
                # Save user session
                session['user_logged_in'] = True
                session['user_id'] = user['id']
                session['user_email'] = user['email']
                session['user_name'] = user['name']
                
                flash(f"Welcome back, {user['name']}! Login successful.", "success")
                return redirect(next_url)
            else:
                flash("Invalid email or password. Please try again.", "error")
        except Exception as e:
            flash(f"Login failed: {e}", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_logged_in', None)
    session.pop('user_id', None)
    session.pop('user_email', None)
    session.pop('user_name', None)
    flash("You have logged out successfully.", "success")
    return redirect(url_for('index'))

# ----------------- ADMIN ROUTING -----------------

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    # If already logged in, redirect to dashboard
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, password))
            admin = cursor.fetchone()
            conn.close()
            
            if admin:
                session['admin_logged_in'] = True
                session['admin_username'] = admin['username']
                flash("Login successful! Welcome to the admin portal.", "success")
                return redirect(url_for('admin_dashboard'))
            else:
                flash("Invalid username or password. Please try again.", "error")
        except Exception as e:
            flash(f"Database error during login: {e}", "danger")
            
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    flash("You have logged out successfully.", "success")
    return redirect(url_for('index'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        flash("Access denied. Please log in first.", "error")
        return redirect(url_for('admin_login'))
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Houses list
        cursor.execute("SELECT * FROM houses ORDER BY id DESC")
        houses = cursor.fetchall()
        
        # Statistics
        cursor.execute("SELECT COUNT(*) as total_houses FROM houses")
        total_houses = cursor.fetchone()['total_houses']
        
        cursor.execute("SELECT COUNT(*) as total_enquiries FROM enquiries")
        total_enquiries = cursor.fetchone()['total_enquiries']
        
        # Total unique enquirers (emails)
        cursor.execute("SELECT COUNT(DISTINCT email) as total_users FROM enquiries")
        total_users = cursor.fetchone()['total_users']
        
        conn.close()
        
        stats = {
            "total_houses": total_houses,
            "total_enquiries": total_enquiries,
            "total_users": total_users
        }
        
        return render_template('admin_dashboard.html', houses=houses, stats=stats)
    except Exception as e:
        flash(f"Failed to load dashboard metrics: {e}", "danger")
        return redirect(url_for('index'))

@app.route('/admin/house/add', methods=['GET', 'POST'])
def add_house():
    if not session.get('admin_logged_in'):
        flash("Access denied.", "error")
        return redirect(url_for('admin_login'))
        
    if request.method == 'POST':
        try:
            title = request.form.get('title')
            location = request.form.get('location')
            price = float(request.form.get('price'))
            bedrooms = int(request.form.get('bedrooms'))
            bathrooms = int(request.form.get('bathrooms'))
            house_type = request.form.get('house_type')
            area_sqft = int(request.form.get('area_sqft'))
            description = request.form.get('description')
            
            # Amenities array to comma-separated
            amenities_list = request.form.getlist('amenities[]')
            amenities = ",".join(amenities_list)
            
            # Handle main image file upload
            main_image_file = request.files.get('image')
            main_filename = ""
            if main_image_file and allowed_file(main_image_file.filename):
                # unique naming using timestamp prefix
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                main_filename = secure_filename(f"{timestamp}_{main_image_file.filename}")
                main_image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], main_filename))
            else:
                flash("A valid main image file is required.", "error")
                return redirect(url_for('add_house'))
                
            # Handle multiple gallery images
            gallery_files = request.files.getlist('gallery[]')
            gallery_filenames = []
            for idx, g_file in enumerate(gallery_files):
                if g_file and allowed_file(g_file.filename):
                    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                    g_filename = secure_filename(f"{timestamp}_gal_{idx}_{g_file.filename}")
                    g_file.save(os.path.join(app.config['UPLOAD_FOLDER'], g_filename))
                    gallery_filenames.append(g_filename)
            gallery_images = ",".join(gallery_filenames) if gallery_filenames else ""
            
            # Insert into database
            conn = get_db_connection()
            cursor = conn.cursor()
            
            sql = """
                INSERT INTO houses (title, location, price, bedrooms, bathrooms, house_type, area_sqft, description, amenities, image, gallery_images)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (
                title, location, price, bedrooms, bathrooms, house_type, area_sqft, 
                description, amenities, main_filename, gallery_images
            ))
            conn.commit()
            conn.close()
            
            flash("Property successfully added to the listings catalog!", "success")
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            flash(f"Error creating rental listing: {e}", "danger")
            
    return render_template('add_house.html')

@app.route('/admin/house/edit/<int:house_id>', methods=['GET', 'POST'])
def edit_house(house_id):
    if not session.get('admin_logged_in'):
        flash("Access denied.", "error")
        return redirect(url_for('admin_login'))
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM houses WHERE id = %s", (house_id,))
        house = cursor.fetchone()
        
        if not house:
            conn.close()
            flash("Requested property to edit not found.", "error")
            return redirect(url_for('admin_dashboard'))
            
        if request.method == 'POST':
            title = request.form.get('title')
            location = request.form.get('location')
            price = float(request.form.get('price'))
            bedrooms = int(request.form.get('bedrooms'))
            bathrooms = int(request.form.get('bathrooms'))
            house_type = request.form.get('house_type')
            area_sqft = int(request.form.get('area_sqft'))
            description = request.form.get('description')
            
            amenities_list = request.form.getlist('amenities[]')
            amenities = ",".join(amenities_list)
            
            # Handle main image replacement
            main_image_file = request.files.get('image')
            main_filename = house['image'] # default to current
            if main_image_file and allowed_file(main_image_file.filename):
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                main_filename = secure_filename(f"{timestamp}_{main_image_file.filename}")
                main_image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], main_filename))
                
            # Handle multiple gallery images upload (append to existing)
            gallery_files = request.files.getlist('gallery[]')
            new_gallery_filenames = []
            for idx, g_file in enumerate(gallery_files):
                if g_file and allowed_file(g_file.filename):
                    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                    g_filename = secure_filename(f"{timestamp}_gal_{idx}_{g_file.filename}")
                    g_file.save(os.path.join(app.config['UPLOAD_FOLDER'], g_filename))
                    new_gallery_filenames.append(g_filename)
                    
            # Concat with old gallery
            if new_gallery_filenames:
                old_gal = house['gallery_images']
                if old_gal:
                    gallery_images = f"{old_gal},{','.join(new_gallery_filenames)}"
                else:
                    gallery_images = ",".join(new_gallery_filenames)
            else:
                gallery_images = house['gallery_images']
                
            # Update database record
            sql = """
                UPDATE houses 
                SET title=%s, location=%s, price=%s, bedrooms=%s, bathrooms=%s, house_type=%s, 
                    area_sqft=%s, description=%s, amenities=%s, image=%s, gallery_images=%s
                WHERE id=%s
            """
            cursor.execute(sql, (
                title, location, price, bedrooms, bathrooms, house_type, 
                area_sqft, description, amenities, main_filename, gallery_images, house_id
            ))
            conn.commit()
            conn.close()
            
            flash("Property details successfully updated!", "success")
            return redirect(url_for('admin_dashboard'))
            
        conn.close()
        
        # Parse active amenities & gallery for edit view
        current_amenities = [am.strip() for am in house['amenities'].split(',') if am.strip()] if house['amenities'] else []
        extra_images = [img.strip() for img in house['gallery_images'].split(',') if img.strip()] if house['gallery_images'] else []
        
        return render_template(
            'edit_house.html', 
            house=house, 
            current_amenities=current_amenities,
            extra_images=extra_images
        )
    except Exception as e:
        flash(f"Failed to edit property: {e}", "danger")
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/house/delete/<int:house_id>', methods=['POST'])
def delete_house(house_id):
    if not session.get('admin_logged_in'):
        flash("Access denied.", "error")
        return redirect(url_for('admin_login'))
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Optional: Delete physical files associated with the house
        cursor.execute("SELECT image, gallery_images FROM houses WHERE id = %s", (house_id,))
        house_images = cursor.fetchone()
        if house_images:
            # Delete main image if it isn't a seed image (to keep seed catalog working if others reset)
            main_img_path = os.path.join(app.config['UPLOAD_FOLDER'], house_images['image'])
            if os.path.exists(main_img_path) and not house_images['image'].startswith('seed_'):
                try:
                    os.remove(main_img_path)
                except Exception:
                    pass
            # Delete gallery images
            if house_images['gallery_images']:
                for img in house_images['gallery_images'].split(','):
                    img_path = os.path.join(app.config['UPLOAD_FOLDER'], img.strip())
                    if os.path.exists(img_path) and not img.strip().startswith('seed_'):
                        try:
                            os.remove(img_path)
                        except Exception:
                            pass
        
        # Perform query deletion (Foreign Key cascade deletes enquiries automatically)
        cursor.execute("DELETE FROM houses WHERE id = %s", (house_id,))
        conn.commit()
        conn.close()
        
        flash("Property listing deleted successfully.", "success")
    except Exception as e:
        flash(f"Failed to delete property listing: {e}", "danger")
        
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/enquiries')
def admin_enquiries():
    if not session.get('admin_logged_in'):
        flash("Access denied.", "error")
        return redirect(url_for('admin_login'))
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get enquiries joined with property titles
        sql = """
            SELECT e.*, h.title as house_title, h.location as house_location
            FROM enquiries e
            LEFT JOIN houses h ON e.house_id = h.id
            ORDER BY e.id DESC
        """
        cursor.execute(sql)
        enquiries = cursor.fetchall()
        conn.close()
        
        return render_template('enquiries.html', enquiries=enquiries)
    except Exception as e:
        flash(f"Failed to load customer enquiries: {e}", "danger")
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/enquiries/delete/<int:enquiry_id>', methods=['POST'])
def delete_enquiry(enquiry_id):
    if not session.get('admin_logged_in'):
        flash("Access denied.", "error")
        return redirect(url_for('admin_login'))
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM enquiries WHERE id = %s", (enquiry_id,))
        conn.commit()
        conn.close()
        
        flash("Enquiry record successfully deleted.", "success")
    except Exception as e:
        flash(f"Failed to delete enquiry: {e}", "danger")
        
    return redirect(url_for('admin_enquiries'))

# ----------------- MAIN EXECUTION -----------------

if __name__ == '__main__':
    # Running on local port 5000 (or 5001 if port is busy)
    port = 5000
    try:
        app.run(host='0.0.0.0', port=port, debug=True)
    except OSError:
        # Fallback if port 5000 is occupied
        print(f"Port {port} is occupied, falling back to port 5001.")
        app.run(host='0.0.0.0', port=port + 1, debug=True)
