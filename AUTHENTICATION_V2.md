# 🔐 Customer Authentication System V2

## Overview

Updated authentication system with complete user registration and login using phone number, email, name, and password.

---

## 🆕 New Customer Registration

### Step 1: Greet
```
Agent: "Hello! Welcome to GroceryHub. Are you a new customer or returning customer?"
User: "New customer"
```

### Step 2: Collect Details
```
Agent: "Great! I'll need a few details to create your account. What's your full name?"
User: "Rajan Kumar"

Agent: "What's your phone number?"
User: "9876543210"

Agent: "What's your email address?"
User: "rajan@example.com"

Agent: "Please create a password for your account"
User: "mypassword123"
```

### Step 3: Registration Complete
```
Agent: "Welcome to GroceryHub, Rajan Kumar! Your account has been created successfully. How can I help you today?"
```

---

## 🔄 Returning Customer Login

### Step 1: Identify
```
Agent: "Hello! Welcome to GroceryHub. Are you a new customer or returning customer?"
User: "Returning customer"
```

### Step 2: Login
```
Agent: "Great! What's your phone number?"
User: "9876543210"

Agent: "And your password?"
User: "mypassword123"
```

### Step 3: Login Success
```
Agent: "Welcome back, Rajan Kumar! I see you last ordered 3 items for ₹450 on November 28. How can I help you today?"
```

### Step 4: Access Order History
```
User: "Show my past orders"
Agent: [Shows order history - authenticated!]

User: "Reorder my last order"
Agent: [Adds items to cart - authenticated!]
```

---

## ❌ Login Failed

```
Agent: "What's your phone number?"
User: "9876543210"

Agent: "And your password?"
User: "wrongpassword"

Agent: "Incorrect password. Please try again or register as a new customer."
```

---

## 📁 Database Structure

**File:** `backend/customers_db.json`

```json
{
  "customers": [
    {
      "name": "Rajan Kumar",
      "email": "rajan@example.com",
      "phone": "9876543210",
      "password": "mypassword123",
      "created_at": "2024-11-28T15:30:00"
    }
  ]
}
```

---

## 🛠️ Function Tools

### 1. `register_customer(name, phone, email, password)`
**Purpose:** Register new customer

**Parameters:**
- `name` - Full name
- `phone` - Phone number (unique identifier)
- `email` - Email address
- `password` - Account password

**Returns:**
- Success: "Welcome to GroceryHub, [name]! Your account has been created..."
- Failure: "An account with this phone number or email already exists..."

---

### 2. `login_customer(phone, password)`
**Purpose:** Login existing customer

**Parameters:**
- `phone` - Phone number
- `password` - Account password

**Returns:**
- Success: "Welcome back, [name]! I see you last ordered..."
- Failure: "Incorrect password. Please try again..."

---

### 3. `show_order_history()` (Protected)
**Requires:** Customer must be logged in
**Returns:** Last 3 orders with details

---

### 4. `reorder_last_order()` (Protected)
**Requires:** Customer must be logged in
**Returns:** Adds previous order items to cart

---

## 🔒 Security Features

### 1. **Unique Identifiers**
- Phone number must be unique
- Email must be unique
- Cannot register with existing phone/email

### 2. **Password Protection**
- Required for login
- Stored in database (in production, should be hashed!)
- Case-sensitive

### 3. **Session Management**
- `is_verified` flag tracks login status
- Order history only accessible when logged in
- Reorder only accessible when logged in

### 4. **Graceful Degradation**
- Failed login doesn't block shopping
- Can still add items and place orders as guest
- Just can't access order history

---

## 🧪 Test Scenarios

### Scenario 1: New Customer Full Flow
```
1. "Hi, I'm a new customer"
2. "My name is John Doe"
3. "My phone is 9999888877"
4. "My email is john@example.com"
5. "My password is john123"
6. [Registration successful]
7. [Add items and place order]
```

### Scenario 2: Returning Customer Success
```
1. "Hi, I'm a returning customer"
2. "My phone is 9999888877"
3. "My password is john123"
4. [Login successful]
5. "Show my past orders"
6. [See order history]
7. "Reorder my last order"
8. [Items added to cart]
```

### Scenario 3: Wrong Password
```
1. "Hi, I'm a returning customer"
2. "My phone is 9999888877"
3. "My password is wrongpass"
4. [Login failed]
5. [Can still shop as guest]
```

### Scenario 4: Duplicate Registration
```
1. "I'm a new customer"
2. "My phone is 9999888877" (already exists)
3. [Registration failed]
4. "An account with this phone number already exists. Please use login instead."
```

---

## 📊 Data Collected

| Field | Purpose | Required | Unique |
|-------|---------|----------|--------|
| **Name** | Personalization | ✅ | ❌ |
| **Phone** | Login ID | ✅ | ✅ |
| **Email** | Contact | ✅ | ✅ |
| **Password** | Security | ✅ | ❌ |
| **Created At** | Tracking | Auto | ❌ |

---

## 🔄 Migration from V1

**Old System (V1):**
- Security questions
- Name-based identification
- Question/answer verification

**New System (V2):**
- Phone + Password login
- Email collection
- Standard authentication

**Benefits:**
- ✅ More secure (password-based)
- ✅ Industry standard
- ✅ Easier to remember (phone + password)
- ✅ Email for future features (receipts, notifications)

---

## 🚀 To Apply Changes

**Restart the backend:**
```cmd
# Terminal 2
Ctrl+C
uv run python src/agent.py dev
```

---

## 🎯 Demo Account

For testing, use:
- **Phone:** 9876543210
- **Password:** demo123
- **Name:** Demo User
- **Email:** demo@groceryhub.com

---

## ⚠️ Production Notes

**For production deployment:**

1. **Hash passwords** - Don't store plain text
   ```python
   import hashlib
   hashed = hashlib.sha256(password.encode()).hexdigest()
   ```

2. **Add email verification**
3. **Add phone OTP verification**
4. **Add password reset functionality**
5. **Add session timeout**
6. **Use proper database (PostgreSQL/MySQL)**

---

**Authentication V2 is now active!** 🔐✨
