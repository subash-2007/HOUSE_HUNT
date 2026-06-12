-- Create database
CREATE DATABASE IF NOT EXISTS rental_house;
USE rental_house;

-- Drop tables if they exist to start fresh (in case of re-run)
DROP TABLE IF EXISTS enquiries;
DROP TABLE IF EXISTS houses;
DROP TABLE IF EXISTS admin;

-- Create admin table
CREATE TABLE admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- Insert default admin
INSERT INTO admin (username, password) VALUES ('admin', 'admin123');

-- Create houses table
CREATE TABLE houses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    location VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    bedrooms INT NOT NULL,
    bathrooms INT NOT NULL,
    house_type VARCHAR(50) NOT NULL,
    area_sqft INT NOT NULL,
    description TEXT NOT NULL,
    amenities TEXT NOT NULL, -- Stored as comma-separated values (e.g., "WiFi, Parking, Swimming Pool")
    image VARCHAR(255) NOT NULL, -- Main image filename
    gallery_images TEXT NULL, -- Comma-separated gallery image filenames
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create enquiries table
CREATE TABLE enquiries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    house_id INT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (house_id) REFERENCES houses(id) ON DELETE CASCADE
);

-- Create users table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL, -- Will store Werkzeug password hashes
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
