# Online Restaurant/Café Menu System

This is a complete, self-contained web application for a restaurant or café menu. It allows a manager to easily manage menu items and categories through a password-protected admin panel, and presents a clean, responsive, Persian-language menu to customers.

## Features

- **Dynamic Menu:** Menu items and categories are loaded directly from a database.
- **Customer View:**
    - Mobile-first, responsive design.
    - Right-to-Left (RTL) layout for Persian text.
    - Clean, modern UI with item images, descriptions, and prices.
    - Category filtering.
- **Admin Panel:**
    - Password protected (`/admin`).
    - **Category Management:** Add, edit, and delete menu categories.
    - **Menu Item Management:** Add, edit, and delete menu items.
    - **Image Uploads:** Easily upload images for each menu item.
    - **Visibility Toggle:** Hide or show items on the customer menu without deleting them.
- **QR Code Generation:**
    - Automatically generates a QR code that links to the customer menu.
    - Downloadable QR code image for printing.
- **Self-Contained:** Runs using Python, Flask, and a simple SQLite database file. No external database setup is required.

## How to Run

### 1. Prerequisites

- Python 3.6+
- `pip` for installing packages

### 2. Installation

Clone or download the project folder. Open your terminal in the project's root directory and install the required Python packages:

```bash
pip install -r requirements.txt
```

### 3. Database Setup

Before running the application for the first time, you need to initialize the database. This will create the `database/menu.db` file and populate it with some sample data.

Run the following command from the project's root directory:

```bash
python -m app.db_setup
```

You only need to do this once.

### 4. Running the Server

To start the Flask development server, run the following command from the project's root directory:

```bash
python -m app.app
```

The server will start, and you will see output similar to this:
```
 * Running on http://127.0.0.1:5000
```

## How to Use

### Customer Menu

- Open your web browser and navigate to `http://127.0.0.1:5000`.
- You will see the main menu, where you can filter by category.

### Admin Panel

- Navigate to `http://127.0.0.1:5000/admin`.
- You will be redirected to the login page.
- The default password is: `admin`
- After logging in, you will have access to the dashboard where you can manage menu items and categories.
- To get the QR code for your menu, click on the "دریافت QR کد" link in the sidebar.
