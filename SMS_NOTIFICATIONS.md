# 📱 SMS Notification System

## Overview

After placing an order, customers receive an SMS confirmation on their registered phone number with:
- ✅ Order ID
- ✅ Number of items
- ✅ Total amount
- ✅ Delivery time
- ✅ Order tracking link

---

## 🎯 How It Works

### 1. Customer Places Order
```
User: "Place my order"
Agent: "Order placed successfully! Your Order ID is ORD20241128_153045. 
        You ordered 3 items for ₹450.00. 
        Confirmation email sent to rajan@example.com and SMS sent to 9876543210. 
        Your order will be delivered within 30-45 minutes."
```

### 2. SMS Sent
- SMS message generated
- Saved to `backend/sms/sms_ORDXXXXXXXX_XXXXXX.txt`
- Contains order summary

### 3. SMS Content

```
GroceryHub Order Confirmation

Hi Rajan Kumar!

Your order has been placed successfully.

Order ID: ORD20241128_153045
Items: 3
Total: ₹450.00

Delivery: 30-45 minutes

Track your order: groceryhub.com/track/ORD20241128_153045

Thank you for shopping with GroceryHub!
```

---

## 📁 File Structure

```
backend/
├── sms/
│   ├── sms_ORD20241128_153045.txt
│   ├── sms_ORD20241128_154230.txt
│   └── .gitkeep
├── emails/
│   ├── email_ORD20241128_153045.html
│   └── email_ORD20241128_154230.html
└── orders/
    ├── order_20241128_153045.json
    └── order_20241128_154230.json
```

---

## 📱 SMS Format

### File Content:
```
To: 9876543210
Timestamp: 2024-11-28T15:30:45.123456

GroceryHub Order Confirmation

Hi Rajan Kumar!

Your order has been placed successfully.

Order ID: ORD20241128_153045
Items: 3
Total: ₹450.00

Delivery: 30-45 minutes

Track your order: groceryhub.com/track/ORD20241128_153045

Thank you for shopping with GroceryHub!
```

---

## 🔧 Technical Details

### Function: `send_sms_notification(phone, order_data)`

**Parameters:**
- `phone` - Customer's phone number
- `order_data` - Complete order dictionary

**Returns:**
- `True` - SMS saved successfully
- `False` - Error occurred

**Process:**
1. Extract order details
2. Build SMS message (160 chars optimized)
3. Save to `backend/sms/` directory
4. Log SMS details

---

## 📊 Dual Notification System

### Both Email & SMS Sent:
```
Agent: "Confirmation email sent to rajan@example.com and SMS sent to 9876543210."
```

### Only Email (No Phone):
```
Agent: "Confirmation email sent to rajan@example.com."
```

### Only SMS (No Email):
```
Agent: "Confirmation SMS sent to 9876543210."
```

### Neither (Guest):
```
Agent: "Order placed successfully! Your Order ID is ORD20241128_153045."
```

---

## 🧪 Test Scenarios

### Scenario 1: Registered Customer (Full)
```
1. Login with:
   - Phone: 9876543210
   - Email: rajan@example.com
2. Place order
3. ✅ Email sent to rajan@example.com
4. ✅ SMS sent to 9876543210
5. Check both:
   - backend/emails/email_ORD*.html
   - backend/sms/sms_ORD*.txt
```

### Scenario 2: Guest Customer
```
1. Add items without login
2. Place order
3. ❌ No email sent
4. ❌ No SMS sent
5. Order still placed successfully
```

---

## 📈 Notification Flow

```
Customer Places Order
        ↓
place_order() function
        ↓
save_order() → order_data
        ↓
    ┌───┴───┐
    ↓       ↓
Email?    SMS?
    ↓       ↓
send_order_email()  send_sms_notification()
    ↓       ↓
email_*.html  sms_*.txt
    ↓       ↓
    └───┬───┘
        ↓
Agent confirms both sent
```

---

## 🚀 Production Deployment

### Current Implementation (Development):
- SMS saved as text files
- Located in `backend/sms/`
- Can be viewed in text editor

### For Production:

**Option 1: Twilio**
```python
from twilio.rest import Client

account_sid = "your_account_sid"
auth_token = "your_auth_token"
client = Client(account_sid, auth_token)

message = client.messages.create(
    body=sms_message,
    from_="+1234567890",  # Your Twilio number
    to=phone
)

print(f"SMS sent: {message.sid}")
```

**Option 2: AWS SNS**
```python
import boto3

sns = boto3.client('sns', region_name='us-east-1')

response = sns.publish(
    PhoneNumber=phone,
    Message=sms_message
)

print(f"SMS sent: {response['MessageId']}")
```

**Option 3: MSG91 (India)**
```python
import requests

url = "https://api.msg91.com/api/v5/flow/"
payload = {
    "flow_id": "your_flow_id",
    "sender": "GRCHUB",
    "mobiles": phone,
    "VAR1": order_id,
    "VAR2": str(total)
}

response = requests.post(url, json=payload, headers={
    "authkey": "your_auth_key"
})
```

---

## 📝 SMS Content Guidelines

### Character Limits:
- **Standard SMS:** 160 characters
- **Long SMS:** 306 characters (2 parts)
- **Current:** ~200 characters (optimized)

### Best Practices:
✅ Include order ID
✅ Show total amount
✅ Mention delivery time
✅ Add tracking link
✅ Keep it concise
✅ Brand name at top
❌ Avoid special characters
❌ Don't use emojis (may not display)

---

## 🔍 Viewing SMS

### Method 1: Open in Text Editor
```cmd
cd voice-agent-day7\backend\sms
notepad sms_ORD20241128_153045.txt
```

### Method 2: View in Console
```cmd
type backend\sms\sms_ORD20241128_153045.txt
```

### Method 3: Check Backend Logs
```
📱 SMS saved: backend/sms/sms_ORD20241128_153045.txt
   To: 9876543210
   Order ID: ORD20241128_153045
```

---

## 💡 Benefits

1. **Instant** - Customer gets immediate confirmation
2. **Accessible** - Works on any phone (no internet needed)
3. **Reliable** - High delivery rate
4. **Trackable** - Order ID for reference
5. **Professional** - Builds trust

---

## 🎯 Future Enhancements

### 1. Delivery Updates
```
"Your order ORD123 is out for delivery! 
Expected arrival: 10 minutes. 
Track: groceryhub.com/track/ORD123"
```

### 2. Order Status Changes
```
"Order ORD123 status: Preparing → Out for Delivery → Delivered"
```

### 3. OTP Verification
```
"Your GroceryHub OTP is: 123456
Valid for 5 minutes."
```

### 4. Promotional SMS
```
"Hi Rajan! Get 20% off on your next order.
Use code: SAVE20
Valid till: Nov 30"
```

### 5. Delivery Confirmation
```
"Order ORD123 delivered successfully!
Rate your experience: groceryhub.com/rate/ORD123"
```

---

## 📊 Comparison: Email vs SMS

| Feature | Email | SMS |
|---------|-------|-----|
| **Delivery** | Delayed | Instant |
| **Format** | HTML/Rich | Plain Text |
| **Length** | Unlimited | 160 chars |
| **Cost** | Free | Paid |
| **Open Rate** | 20-30% | 98% |
| **Internet** | Required | Not Required |
| **Details** | Complete | Summary |

**Best Practice:** Send both! 📧📱
- Email for complete details
- SMS for instant notification

---

## 🔐 Privacy & Compliance

### Data Protection:
- Phone numbers stored securely
- SMS content doesn't include sensitive data
- No credit card or password in SMS

### Opt-out:
- Add unsubscribe option (production)
- Respect DND (Do Not Disturb) lists
- Comply with TRAI regulations (India)

### GDPR Compliance:
- Get consent before sending SMS
- Allow users to opt-out
- Delete data on request

---

## 📱 SMS Templates

### Order Confirmation:
```
GroceryHub: Order ORD{id} placed! 
{items} items, ₹{total}
Delivery: 30-45 min
Track: groceryhub.com/t/{id}
```

### Order Dispatched:
```
GroceryHub: Order ORD{id} is on the way!
Arriving in 15 min
Track: groceryhub.com/t/{id}
```

### Order Delivered:
```
GroceryHub: Order ORD{id} delivered!
Thank you for shopping with us.
Rate: groceryhub.com/r/{id}
```

---

**SMS notification system is now active!** 📱✨

Every order automatically sends both email and SMS confirmations!
