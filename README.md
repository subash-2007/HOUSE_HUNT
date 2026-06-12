# HomeHunt – Rental House Finder

HomeHunt is a premium, modern full-stack rental house listing and enquiry management web application. It connects property owners directly with potential tenants with zero broker commission.

---

## 🚀 Technology Stack

- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript (Vanilla ES6)
- **Backend**: Python Flask
- **Database**: MySQL 8.0+
- **Styling Design**: Responsive grid system, Custom HSL tailored colors, Glassmorphism elements, micro-interactions, and visual hover effects.

---

## ✨ Features

### User Platform
- **Landing Hero Banner**: A professional real estate welcome display.
- **Instant Live Search & Filters**: Instant client-side search by name, location, or type, plus filters for Rent Range, Bedrooms (BHK), and House Type with zero latency.
- **Client-side Sorting & Pagination**: Sort listings by latest properties or price (low-to-high, high-to-low) with dynamic pagination.
- **Property Details Gate**: Property specs (bedrooms, bathrooms, sqft, price), location maps, list of amenities, and description are gated for signed-up/logged-in users only.
- **Image Gallery Carousel**: Interactive Bootstrap slider gallery displaying multiple high-resolution property interior and exterior photos.
- **Lead / Enquiry Submission**: Contact owner directly from property pages. Leads are stored in the database.
- **General Support**: A dedicated contact page containing local maps, phone contact numbers, support email address, and general support messaging.

### Admin Portal
- **Dashboard Metrics Panel**: Displays real-time summary statistics including Total Houses listed, Total Enquiries received, and Total unique enquirers.
- **Listing Management (CRUD)**:
  - Add new properties with details, location dropdowns, and multiple file uploads (Main image banner + gallery image files).
  - Edit existing properties, modify detail fields, change main images, and append new photos to the gallery.
  - Delete property listings (which cascades and cleans up associated enquiries and files).
- **Enquiry Management**: View enquirer names, email addresses, phone contacts, timestamps, associated properties, and messages with an option to delete enquiry records.

---

## ⚙️ How to Setup and Run Locally

### Prerequisites
Make sure you have the following installed on your local computer:
1. Python (version 3.8 or higher)
2. MySQL Server (running on local port `3306`)

---

### Step 1: Clone or Open Project Folder
Open your terminal and navigate to the project directory:
```bash
cd d:\HOUSE
```

---

### Step 2: Set Up MySQL Database
Create the database and tables using the provided SQL script:

1. Start your local MySQL server.
2. Run the SQL script `database/rental_house.sql` to initialize the database schema and insert default credentials. 
   *(You can execute this from your command line using your MySQL client, or import it via phpMyAdmin/MySQL Workbench)*:
   ```bash
   mysql -u root -p < database/rental_house.sql
   ```

> 💡 **Local DB Settings Note**:
> By default, the application connects to MySQL on `localhost` using:
> - **Username**: `root`
> - **Password**: `subash05`
> - **Database**: `rental_house`
>
> If you have a different root password, update the `DB_CONFIG` dictionary at the top of the [app.py](app.py) file.

---

### Step 3: Install Dependencies
Install the required Python packages:
```bash
pip install -r requirements.txt
```

---

### Step 4: Run the Flask Application
Start the Flask local development server:
```bash
python app.py
```

The application will automatically check the database connection, seed **15 high-quality sample rental houses** with realistic descriptions and downloaded Unsplash imagery, and launch the web server.

- **URL**: [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 🔐 Credentials

### Admin Dashboard Access
Go to the **Admin Login** button on the navbar or navigate to [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login):
- **Username**: `admin`
- **Password**: `admin123`

### Public User Testing
Create a new tenant account on the registration page, or use any newly created login credentials to test details restrictions.

---

## 📁 Project Directory Structure

```text
rental-house/
│
├── app.py                      # Flask main entrypoint (Routing, controllers, and seeding)
├── requirements.txt            # Python dependencies configuration
│
├── database/
│   └── rental_house.sql        # MySQL schemas definition script
│
├── static/
│   ├── css/
│   │   └── style.css           # Premium real estate theme stylesheet
│   ├── js/
│   │   └── search.js           # Client-side instant filter, search, & pagination script
│   └── uploads/                # Directory storing uploaded listing images
│
└── templates/
    ├── base.html               # Shared navbar, alerts, and footer layout template
    ├── index.html              # Landing home catalog listing and search page
    ├── house_details.html      # Individual property description, gallery, & contact form
    ├── login.html              # User login gate
    ├── register.html           # User account sign-up form
    ├── about.html              # About company vision and services page
    ├── contact.html            # Contact support form and address details page
    ├── admin_login.html        # Admin sign-in portal
    ├── admin_dashboard.html    # Admin panel summary statistics and CRUD listings table
    ├── add_house.html          # Admin add property form (with multi-image upload & preview)
    ├── edit_house.html         # Admin edit property form (with image replacements & preview)
    └── enquiries.html          # Admin customer enquiries table and delete triggers
```
