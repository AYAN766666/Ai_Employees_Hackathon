# 🚀 Complete Real-World Testing Guide

## ✅ All Services Configured and Ready!

Your project is fully configured. Here's how to test each service with REAL examples:

---

## 📧 1. EMAIL TEST (Gmail)

### What it does:
- Checks your Gmail inbox for new emails
- Sends a test email to aayanu52@gmail.com

### Run the test:
```bash
python test_email_sending.py
```

### Or manually send email:
```python
from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.email_mcp import EmailMCP

logger = Logger()
file_manager = FileManager()
email = EmailMCP(logger, file_manager)

# Send email
result = email.send_email(
    to="aayanu52@gmail.com",
    subject="Test from AI Employee",
    body="Hello! This is a test email from your AI system."
)

print(result)
```

### Expected Result:
- ✓ Email approval file created in `Pending_Approval/` folder
- Move file to `Approved/` folder to actually send
- Check your Gmail inbox for the email

---

## 💼 2. LINKEDIN TEST

### What it does:
- Opens browser with LinkedIn
- Auto-logs in with your credentials (aayanu52@gmail.com / HelloWorld)
- Posts a real update to your LinkedIn profile

### Run the test:
```bash
python quick_linkedin_test.py
```

### Example post that will be posted:
```
🚀 Excited to share my latest project!

I've built an AI-powered employee system that automates:
✅ Email management
✅ Social media posting
✅ WhatsApp messaging
✅ Odoo ERP integration

#AI #Automation #Technology
```

### Expected Result:
- Browser opens with LinkedIn
- Auto-login (or manual login if credentials fail)
- Post appears on your LinkedIn profile
- Check: https://www.linkedin.com/in/your-profile

---

## 📱 3. WHATSAPP TEST

### What it does:
- Opens browser with WhatsApp Web
- Sends real message to your number: 03198130598
- Uses Playwright browser automation

### Run the test:
```bash
python quick_whatsapp_test.py
```

### Message that will be sent:
```
Hello! 👋

This is a test message from your AI Employee system.

If you received this, WhatsApp automation is working! ✅

Sent at: [current time]

Best regards,
Your AI Employee 🤖
```

### Expected Result:
- Browser opens with WhatsApp Web
- Scan QR code if not logged in (use your phone)
- Message sent to 03198130598
- Check your WhatsApp for the message!

---

## 🏢 4. ODOO TEST

### What it does:
- Tests connection to Odoo ERP
- Shows clear error messages if not running

### First, START ODOO:
```bash
python odoo_launcher.py
```

OR use mock server for testing:
```bash
python mock_odoo_server.py
```

### Then test connection:
```bash
python quick_odoo_test.py
```

### Expected Result:
- If Odoo running: ✓ Connected successfully
- If Odoo not running: Clear error with instructions

---

## 🎯 RUN ALL TESTS TOGETHER

### Comprehensive test (interactive):
```bash
python test_real_world.py
```

This will:
1. Check Gmail inbox
2. Send test email
3. Post to LinkedIn
4. Send WhatsApp message
5. Test Odoo connection

---

## 📋 YOUR CONFIGURATION (.env)

```env
# Email
GMAIL_ADDRESS=aayanu52@gmail.com
GMAIL_APP_PASSWORD=wvkx mqvu umlz trwd

# LinkedIn (for Playwright auto-login)
LINKEDIN_EMAIL=aayanu52@gmail.com
LINKEDIN_PASSWORD=HelloWorld

# WhatsApp (your number)
WHATSAPP_DEFAULT_NUMBER=923198130598

# Odoo
ODOO_URL=http://localhost:8069
ODOO_DB=odoo_db
ODOO_USERNAME=admin
ODOO_PASSWORD=admin
```

---

## 🔍 TROUBLESHOOTING

### Email Issues:
**Problem:** Email not sending
**Fix:** 
1. Check GMAIL_APP_PASSWORD in .env
2. Generate new app password: https://myaccount.google.com/apppasswords
3. Update .env file

### LinkedIn Issues:
**Problem:** Login fails
**Fix:**
1. Check LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env
2. Browser will open for manual login if auto-login fails
3. Solve any captcha manually

### WhatsApp Issues:
**Problem:** QR code not appearing
**Fix:**
1. Refresh WhatsApp Web page
2. Open WhatsApp on phone
3. Go to Settings > Linked Devices
4. Scan QR code

### Odoo Issues:
**Problem:** Connection refused
**Fix:**
1. Start Odoo: `python odoo_launcher.py`
2. Or use mock: `python mock_odoo_server.py`
3. Wait 10 seconds for server to start

---

## ✅ CHECKLIST

Before testing, make sure:

- [ ] `.env` file has correct credentials
- [ ] Python packages installed: `pip install playwright google-auth google-auth-oauthlib google-api-python-client`
- [ ] Playwright browsers installed: `playwright install`
- [ ] Internet connection working
- [ ] For Odoo: Server running

---

## 🎉 SUCCESS CRITERIA

### Email Test Success:
- ✓ Approval file created in Pending_Approval/
- ✓ After approval, email appears in Gmail sent folder
- ✓ Email received at aayanu52@gmail.com

### LinkedIn Test Success:
- ✓ Browser opens automatically
- ✓ Post appears on LinkedIn profile
- ✓ Can see post at linkedin.com/feed

### WhatsApp Test Success:
- ✓ Browser opens with WhatsApp Web
- ✓ Message received on phone 03198130598
- ✓ Can read message in WhatsApp

### Odoo Test Success:
- ✓ Connection established
- ✓ Can fetch data from Odoo
- ✓ No connection errors

---

## 📞 QUICK TEST COMMANDS

```bash
# Test each service individually
python quick_whatsapp_test.py    # WhatsApp to your number
python quick_linkedin_test.py    # LinkedIn post
python quick_odoo_test.py        # Odoo connection
python test_email_sending.py     # Email test

# Start Odoo server
python odoo_launcher.py

# Run main system
python main.py
```

---

## 🚀 READY TO TEST!

**All services are configured and ready!**

Run the tests above to see everything in action.

**Your number 03198130598 will receive WhatsApp message!**
**Your LinkedIn will get a new post!**
**Your Gmail will send/receive emails!**

---

**Good luck! 🎉**
