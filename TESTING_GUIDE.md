# 🧪 Complete Testing Guide - Day 7

## 🚀 Quick Start

### Step 1: Start All Services

**Terminal 1 - LiveKit Server:**
```cmd
cd voice-agent-day7\livekit
livekit-server.exe --dev
```
Wait for: "server started on :7880"

**Terminal 2 - Backend Agent:**
```cmd
cd voice-agent-day7\backend
uv run python src/agent.py dev
```
Wait for:
- "DAY 7 FOOD & GROCERY ORDERING AGENT LOADED"
- "✅ Loaded 25 items from catalog"
- "✅ Loaded 7 recipes"
- "agent connected"

**Terminal 3 - Frontend:**
```cmd
cd voice-agent-day7\frontend
pnpm dev
```
Wait for: "ready on localhost:3000"

**Step 2: Open Browser**
- Go to: http://localhost:3000
- Click "Connect"
- Allow microphone

---

## ✅ Test Checklist

### Test 1: New Customer Registration ⭐
```
You: "Hi, I'm a new customer"
Agent: "Great! What's your full name?"

You: "Rajan Kumar"
Agent: "What's your phone number?"

You: "9876543210"
Agent: "What's your email?"

You: "rajan@example.com"
Agent: "Create a password"

You: "mypass123"
Agent: "Welcome to GroceryHub, Rajan Kumar! Your account created successfully!"
```

**✅ Expected:**
- Registration successful
- Customer saved to `backend/customers_db.json`

---

### Test 2: Add Items to Cart ⭐
```
You: "Add 2 whole wheat bread"
Agent: "Added 2 loaf of Whole Wheat Bread to cart"

You: "Add 1 milk"
Agent: "Added 1 1L of Full Cream Milk to cart"

You: "Add eggs"
Agent: "Added 1 12 pieces of Brown Eggs to cart"
```

**✅ Expected:**
- Items added successfully
- Agent confirms each addition

---

### Test 3: Recipe Bundling ⭐⭐⭐ (KEY FEATURE!)
```
You: "I need ingredients for a peanut butter sandwich"
Agent: "I've added ingredients for peanut butter sandwich: Whole Wheat Bread, Peanut Butter"

You: "Also get me ingredients for pasta for two"
Agent: "I've added ingredients for pasta for two: Penne Pasta, Tomato Pasta Sauce, Cheese Slices"
```

**✅ Expected:**
- Multiple items added automatically
- Agent lists all items added

**Available Recipes:**
- "peanut butter sandwich"
- "pasta for two"
- "dal rice"
- "breakfast combo"
- "snack time"
- "jam sandwich"
- "cheese sandwich"

---

### Test 4: Cart Management ⭐
```
You: "Show my cart"
Agent: [Lists all items with quantities and total]

You: "Make the bread quantity 3"
Agent: "Updated Whole Wheat Bread quantity to 3"

You: "Remove eggs"
Agent: "Removed Brown Eggs from cart"

You: "Show my cart again"
Agent: [Shows updated cart]
```

**✅ Expected:**
- Cart displays correctly
- Quantities update
- Items remove successfully

---

### Test 5: Place Order with Notifications ⭐⭐⭐
```
You: "Place my order"
Agent: "Order placed successfully! Your Order ID is ORD20241128_163045. 
        You ordered 5 items for ₹450.00. 
        Confirmation email sent to rajan@example.com and SMS sent to 9876543210. 
        Your order will be delivered within 30-45 minutes."
```

**✅ Expected:**
- Order ID announced
- Email notification mentioned
- SMS notification mentioned

**✅ Check Files:**
1. **Order JSON:**
   ```cmd
   cd backend\orders
   dir
   ```
   Should see: `order_YYYYMMDD_HHMMSS.json`

2. **Email HTML:**
   ```cmd
   cd backend\emails
   dir
   start email_ORD*.html
   ```
   Opens beautiful HTML email in browser

3. **SMS Text:**
   ```cmd
   cd backend\sms
   type sms_ORD*.txt
   ```
   Shows SMS message

---

### Test 6: Logout & Login ⭐⭐
**Refresh the page or start new session**

```
You: "Hi, I'm a returning customer"
Agent: "What's your phone number?"

You: "9876543210"
Agent: "And your password?"

You: "mypass123"
Agent: "Welcome back, Rajan Kumar! I see you last ordered 5 items for ₹450.00 on November 28. How can I help you today?"
```

**✅ Expected:**
- Login successful
- Past order mentioned
- Authenticated

---

### Test 7: Order History (Authenticated) ⭐⭐
```
You: "Show my past orders"
Agent: [Shows last 3 orders with details]
```

**✅ Expected:**
- Order history displayed
- Shows order dates, items, totals
- Only works after login

---

### Test 8: Reorder Last Order (Authenticated) ⭐⭐
```
You: "Reorder my last order"
Agent: "I've added your previous order to the cart: Whole Wheat Bread x3, Full Cream Milk x1, Penne Pasta x1..."

You: "Show my cart"
Agent: [Shows all items from previous order]

You: "Place my order"
Agent: [Places order with notifications]
```

**✅ Expected:**
- Previous order items added to cart
- Can modify before placing
- New order created

---

### Test 9: Wrong Password ⭐
**Refresh page**

```
You: "I'm a returning customer"
Agent: "What's your phone number?"

You: "9876543210"
Agent: "And your password?"

You: "wrongpassword"
Agent: "Incorrect password. Please try again or register as a new customer."
```

**✅ Expected:**
- Login fails
- Can still shop as guest

---

### Test 10: Guest Shopping (No Login) ⭐
**Refresh page**

```
You: "Add 2 bread"
Agent: "Added 2 loaf of Whole Wheat Bread to cart"

You: "Place my order"
Agent: "Order placed successfully! Your Order ID is ORD20241128_163500. 
        You ordered 2 items for ₹90.00. 
        Your order will be delivered within 30-45 minutes."
```

**✅ Expected:**
- Can shop without login
- Order placed successfully
- No email/SMS (no credentials)

---

## 🎯 Complete Feature Test Matrix

| Feature | Test | Status |
|---------|------|--------|
| **Registration** | New customer signup | ⬜ |
| **Login** | Phone + password | ⬜ |
| **Add Items** | Individual items | ⬜ |
| **Recipe Bundling** | "ingredients for X" | ⬜ |
| **Cart Display** | Show cart | ⬜ |
| **Update Quantity** | Change item qty | ⬜ |
| **Remove Items** | Delete from cart | ⬜ |
| **Place Order** | Complete purchase | ⬜ |
| **Email Notification** | HTML email sent | ⬜ |
| **SMS Notification** | Text message sent | ⬜ |
| **Order History** | View past orders | ⬜ |
| **Reorder** | Repeat last order | ⬜ |
| **Wrong Password** | Login failure | ⬜ |
| **Guest Shopping** | No login required | ⬜ |

---

## 🔍 Verification Steps

### After Each Order:

**1. Check Order JSON:**
```cmd
cd voice-agent-day7\backend\orders
notepad order_YYYYMMDD_HHMMSS.json
```
Should contain:
- order_id
- timestamp
- customer_name
- customer_email
- cart (items and total)
- status: "placed"

**2. Check Email HTML:**
```cmd
cd voice-agent-day7\backend\emails
start email_ORD*.html
```
Should show:
- Beautiful HTML design
- Order ID prominently
- Complete item list
- Total amount highlighted
- Delivery information

**3. Check SMS Text:**
```cmd
cd voice-agent-day7\backend\sms
type sms_ORD*.txt
```
Should contain:
- To: phone number
- Order ID
- Item count
- Total amount
- Delivery time

**4. Check Customer Database:**
```cmd
cd voice-agent-day7\backend
notepad customers_db.json
```
Should contain:
- name
- email
- phone
- password
- created_at

---

## 🐛 Troubleshooting

### Issue: Agent Not Responding
**Fix:**
1. Check Terminal 2 for errors
2. Verify all 3 services running
3. Refresh browser (Ctrl+F5)
4. Check microphone permissions

### Issue: Items Not Found
**Fix:**
- Use exact item names from catalog
- Try: "bread", "milk", "eggs", "pasta"
- Check: `backend/catalog/food_catalog.json`

### Issue: Recipe Not Working
**Fix:**
- Use exact recipe keywords
- Try: "peanut butter sandwich", "pasta for two"
- Check: `backend/recipes/recipe_mappings.json`

### Issue: Login Failed
**Fix:**
- Verify phone number: 9876543210
- Verify password: mypass123
- Check: `backend/customers_db.json`

### Issue: No Email/SMS
**Fix:**
- Must be logged in (have email/phone)
- Check backend terminal for confirmation
- Verify files created in emails/ and sms/ folders

---

## 📊 Expected Console Output

### Terminal 2 (Backend) Should Show:

```
========== DAY 7 FOOD & GROCERY ORDERING AGENT LOADED ==========

✅ Loaded 25 items from catalog
✅ Loaded 7 recipes

🛒 FOOD & GROCERY ORDERING AGENT - GROCERYHUB

agent connected

👤 Customer name set: Rajan Kumar
✅ New customer registered: Rajan Kumar (9876543210)

🛒 Added 2 loaf of Whole Wheat Bread to cart
🛒 Added 1 1L of Full Cream Milk to cart
🍽️ Added recipe ingredients: Whole Wheat Bread, Peanut Butter

✅ ORDER PLACED: backend/orders/order_20241128_163045.json
   Order ID: ORD20241128_163045
   Customer: Rajan Kumar
   Email: rajan@example.com
   Items: 5
   Total: ₹450.00

📧 Email saved: backend/emails/email_ORD20241128_163045.html
   To: rajan@example.com
   Order ID: ORD20241128_163045

📱 SMS saved: backend/sms/sms_ORD20241128_163045.txt
   To: 9876543210
   Order ID: ORD20241128_163045
```

---

## 🎬 Demo Video Script

**For LinkedIn video:**

1. **Introduction (10 sec)**
   - "Day 7 - GroceryHub Voice Agent"

2. **Registration (20 sec)**
   - Show new customer signup
   - Name, phone, email, password

3. **Recipe Bundling (30 sec)** ⭐ KEY FEATURE
   - "Ingredients for peanut butter sandwich"
   - Show multiple items added
   - "Ingredients for pasta for two"

4. **Cart Management (15 sec)**
   - Show cart
   - Update quantity
   - Remove item

5. **Place Order (20 sec)**
   - Place order
   - Show Order ID
   - Mention email + SMS

6. **Show Notifications (20 sec)**
   - Open email HTML in browser
   - Show SMS text file
   - Show order JSON

7. **Reorder (15 sec)**
   - Login as returning customer
   - "Reorder my last order"
   - Items added automatically

8. **Closing (10 sec)**
   - "Complete shopping system with authentication and notifications!"

**Total: ~2.5 minutes**

---

## ✅ Final Checklist

Before recording video:

- [ ] All 3 services running
- [ ] Browser connected
- [ ] Microphone working
- [ ] Tested registration
- [ ] Tested recipe bundling
- [ ] Tested order placement
- [ ] Email file created
- [ ] SMS file created
- [ ] Order JSON created
- [ ] Tested login
- [ ] Tested order history
- [ ] Tested reorder

---

**Ready to test! Start with Test 1 and work through all tests.** 🚀

Good luck! 🎉
