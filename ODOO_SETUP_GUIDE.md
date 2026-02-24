# Odoo Setup Guide for Personal AI Employee

## ✅ Odoo Configuration - Already Set

Your `.env` file has been updated with Odoo credentials:
```env
ODOO_URL=http://localhost:8069
ODOO_DB=odoo_db
ODOO_USERNAME=admin
ODOO_PASSWORD=admin
```

## 📋 Choose Your Odoo Setup Method:

### Method 1: Docker (RECOMMENDED - Easiest)

1. **Install Docker Desktop:**
   - Download from: https://www.docker.com/products/docker-desktop/
   - Install and restart your computer

2. **Run Odoo with Docker:**
   ```bash
   docker run -d --name odoo -p 8069:8069 odoo:16.0
   ```

3. **Access Odoo:**
   - Open: http://localhost:8069
   - Database: Create new database named "odoo_db"
   - Master Password: admin
   - Email: admin
   - Password: admin

### Method 2: Install Odoo Locally (Advanced)

1. **Install Odoo:**
   ```bash
   pip install odoo
   ```

2. **Create Odoo Config File (odoo.conf):**
   ```ini
   [options]
   admin_passwd = admin
   db_host = localhost
   db_port = 5432
   db_user = odoo
   db_password = odoo
   data_dir = odoo_data
   addons_path = C:/Program Files/Odoo/server/odoo/addons
   http_port = 8069
   ```

3. **Install PostgreSQL:**
   - Download from: https://www.postgresql.org/download/windows/
   - Create database user: odoo / password: odoo

4. **Start Odoo:**
   ```bash
   odoo -c odoo.conf
   ```

### Method 3: Use Mock Odoo (For Testing Only)

For testing purposes, you can use the mock Odoo server:

```bash
python mock_odoo_server.py
```

This creates a basic Odoo-like API for testing the integration.

## ✅ After Odoo is Running:

1. **Create Database:**
   - Go to http://localhost:8069
   - Click "Create Database"
   - Database name: `odoo_db`
   - Master password: `admin`
   - Email: `admin`
   - Password: `admin`

2. **Install Required Apps in Odoo:**
   - Invoicing
   - Contacts
   - Settings

3. **Test Integration:**
   ```bash
   python src/main.py --status
   ```

   You should see:
   ```
   Odoo Integration: ✅ Connected
   ```

## 🚀 Quick Start Commands:

### With Docker:
```bash
# Start Odoo
docker start odoo

# Open in browser
start http://localhost:8069

# Stop Odoo
docker stop odoo
```

### Test Integration:
```bash
cd E:\Ai_Employees\Employees
python src\main.py --status
```

## 📊 Current Status:

| Component | Status |
|-----------|--------|
| Odoo URL | ✅ Configured |
| Odoo Credentials | ✅ Set |
| Odoo Server | ⏳ Needs to be started |
| Integration | ⏳ Waiting for Odoo |

## 🎯 Next Steps:

1. **Choose a setup method above** (Docker recommended)
2. **Start Odoo server**
3. **Create database: odoo_db**
4. **Run: `python src\main.py --status`**
5. **Odoo integration will be active!**

## 📝 Notes:

- Odoo takes 30-60 seconds to fully start
- Keep Odoo running while using Personal AI Employee
- All Odoo actions will be logged in `/logs` folder
- Invoice creation and partner management will work automatically
