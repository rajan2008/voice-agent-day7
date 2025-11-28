# 📧 Gmail SMTP Setup Guide

## 🎯 Send Real Emails for FREE!

Follow these steps to send actual order confirmation emails to customers.

---

## Step 1: Get Gmail App Password

### Option A: If 2-Step Verification is ON

1. Go to: https://myaccount.google.com/apppasswords
2. Sign in to your Gmail account
3. Click "Select app" → Choose "Mail"
4. Click "Select device" → Choose "Other (Custom name)"
5. Type: "GroceryHub"
6. Click "Generate"
7. Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)
8. **Save this password** - you'll need it!

### Option B: If 2-Step Verification is OFF

1. Go to: https://myaccount.google.com/security
2. Enable "2-Step Verification" first
3. Then follow Option A above

---

## Step 2: Update .env.local File

Open: `voice-agent-day7/backend/.env.local`

Update these lines:

```env
# Email Configuration (Gmail SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your_email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
SMTP_FROM_NAME=GroceryHub
```

### Example:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=rajan.kumar@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
SMTP_FROM_NAME=GroceryHub
```

**Important:**
- Use your actual Gmail address
- Use the App Password (not your regular password)
- Remove spaces from App Password or keep them (both work)

---

## Step 3: Restart Backend

```cmd
# Terminal 2
Ctrl+C
uv run python src/agent.py dev
```

---

## Step 4: Test It!

### Place an Order:

1. Register with your real email
2. Add items to cart
3. Place order
4. **Check your email inbox!** 📧

### Expected Output in Terminal:

```
✅ Email sent successfully to: customer@gmail.com
   From: your_email@gmail.com
   Order ID: ORD20241128_165500
```

---

## 🧪 Test Email

### Quick Test:
```
1. Login/Register with YOUR real email
2. Add 1 item
3. Place order
4. Check your Gmail inbox
5. Should receive beautiful HTML email!
```

---

## ✅ What You'll Receive:

**Subject:** Order Confirmation - ORD20241128_165500

**From:** GroceryHub <your_email@gmail.com>

**Content:**
- Beautiful HTML design
- Order ID
- Complete item list
- Total amount
- Delivery information

---

## 🐛 Troubleshooting

### Issue: "Username and Password not accepted"

**Fix:**
- Make sure you're using App Password, not regular password
- Check 2-Step Verification is enabled
- Regenerate App Password if needed

### Issue: "SMTP Authentication Error"

**Fix:**
- Verify email address is correct
- Verify App Password is correct (no extra spaces)
- Check internet connection

### Issue: Email not received

**Fix:**
- Check spam/junk folder
- Verify email address is correct
- Check Terminal 2 for error messages
- Try with different email address

### Issue: "SMTP not configured"

**Fix:**
- Make sure .env.local has all SMTP settings
- Restart backend after updating .env.local
- Check for typos in variable names

---

## 🔒 Security Notes

### Keep Safe:
- ✅ App Password is in .env.local (not committed to Git)
- ✅ .env.local is in .gitignore
- ✅ Never share your App Password
- ✅ Can revoke App Password anytime

### Revoke Access:
1. Go to: https://myaccount.google.com/apppasswords
2. Find "GroceryHub"
3. Click "Remove"

---

## 📊 Email Sending Flow

```
Customer Places Order
        ↓
place_order() function
        ↓
send_order_email() called
        ↓
    ┌───┴───┐
    ↓       ↓
Save to    Send via
File       Gmail SMTP
    ↓       ↓
Backup   Real Email
Created  Delivered!
```

**Both happen:**
- File saved (backup)
- Email sent (real)

---

## 💡 Benefits

✅ **Free** - No cost for Gmail SMTP
✅ **Reliable** - Gmail's infrastructure
✅ **Professional** - Beautiful HTML emails
✅ **Instant** - Delivered in seconds
✅ **Trackable** - See in Gmail Sent folder

---

## 📈 Limits

**Gmail Free Account:**
- 500 emails per day
- 100 recipients per email
- More than enough for testing!

**For Production:**
- Use SendGrid (100 emails/day free)
- Use Mailgun (5,000 emails/month free)
- Use AWS SES (62,000 emails/month free)

---

## 🎬 For Your Demo Video

**Show this:**

1. Place order
2. Agent says "Email sent to..."
3. **Open your actual Gmail inbox**
4. **Show the email received!**
5. Open the email
6. Show beautiful HTML design

**This is impressive!** Real email delivery! 📧✨

---

## ✅ Setup Checklist

- [ ] 2-Step Verification enabled on Gmail
- [ ] App Password generated
- [ ] .env.local updated with:
  - [ ] SMTP_EMAIL
  - [ ] SMTP_PASSWORD
  - [ ] SMTP_FROM_NAME
- [ ] Backend restarted
- [ ] Test order placed
- [ ] Email received in inbox

---

**Once configured, every order automatically sends a real email!** 📧🚀
