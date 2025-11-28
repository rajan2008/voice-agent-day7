# 🔐 Customer Authentication System

## Overview

Day 7 now includes secure customer authentication similar to Day 6's fraud detection system. Customers must verify their identity to access order history.

---

## 🔄 How It Works

### For New Customers:

1. **Provide Name**
   ```
   User: "My name is Rajan"
   Agent: "Welcome to GroceryHub, Rajan! Since this is your first time, I'll need to set up a security question..."
   ```

2. **Set Security Question**
   ```
   User: "My security question is: What is my favorite color?"
   Agent: "Great! And what's the answer?"
   User: "Blue"
   Agent: "Perfect! Your security question has been set. You're all set up!"
   ```

3. **Place Order** (normal flow)

---

### For Returning Customers:

1. **Provide Name**
   ```
   User: "My name is Rajan"
   Agent: "Welcome back, Rajan! For security, please answer your security question: What is your favorite color?"
   ```

2. **Verify Identity**
   ```
   User: "Blue"
   Agent: "Perfect! Identity verified. I see you last ordered 3 items for ₹450 on November 28..."
   ```

3. **Access Order History**
   ```
   User: "Show my past orders"
   Agent: [Shows order history - only after verification]
   
   User: "Reorder my last order"
   Agent: [Adds items to cart - only after verification]
   ```

---

### If Verification Fails:

```
User: "Red" (wrong answer)
Agent: "Sorry, that answer is incorrect. For security reasons, I cannot access your order history. You can still place a new order though."
```

Customer can still:
- ✅ Add items to cart
- ✅ Place new orders
- ❌ Cannot see order history
- ❌ Cannot reorder past orders

---

## 📁 Database Structure

**File:** `backend/customers_db.json`

```json
{
  "customers": [
    {
      "name": "Rajan",
      "security_question": "What is my favorite color?",
      "security_answer": "blue",
      "created_at": "2024-11-28T15:30:00"
    }
  ]
}
```

---

## 🛠️ Function Tools Added

### 1. `set_customer_name(name)`
- Checks if customer exists
- If existing → Asks security question
- If new → Prompts to create security question

### 2. `verify_customer(answer)`
- Verifies security answer
- If correct → Grants access to order history
- If wrong → Denies access but allows new orders

### 3. `set_security_question(question, answer)`
- Creates security question for new customers
- Stores in customers_db.json
- Automatically verifies customer after setup

### 4. `show_order_history()` (Updated)
- ✅ Requires verification
- Shows last 3 orders
- Only for verified customers

### 5. `reorder_last_order()` (Updated)
- ✅ Requires verification
- Adds previous order to cart
- Only for verified customers

---

## 🔒 Security Features

1. **Case-Insensitive Answers**
   - "Blue" = "blue" = "BLUE"

2. **Protected Order History**
   - Cannot access without verification
   - Prevents unauthorized access

3. **Graceful Failure**
   - Failed verification doesn't block new orders
   - Customer can still shop

4. **Persistent Storage**
   - Security questions saved in JSON
   - Available across sessions

---

## 🧪 Test Scenarios

### Scenario 1: New Customer Setup
```
1. "Hi, my name is John"
2. "My security question is: What is my pet's name?"
3. "Buddy"
4. [Place order]
```

### Scenario 2: Returning Customer (Success)
```
1. "Hi, my name is John"
2. "Buddy" (correct answer)
3. "Show my past orders"
4. [See order history]
5. "Reorder my last order"
```

### Scenario 3: Returning Customer (Failed)
```
1. "Hi, my name is John"
2. "Max" (wrong answer)
3. "Show my past orders"
4. [Denied - verification required]
5. [Can still add items and place new order]
```

---

## 🔄 To Apply Changes

**Restart the backend:**
```cmd
# Terminal 2
Ctrl+C
uv run python src/agent.py dev
```

---

## 📊 Comparison with Day 6

| Feature | Day 6 (Fraud) | Day 7 (Shopping) |
|---------|---------------|------------------|
| **Purpose** | Verify transaction | Protect order history |
| **Database** | SQLite | JSON |
| **Verification** | Card + Security Q | Name + Security Q |
| **On Failure** | Call ends | Can still shop |
| **Data Protected** | Fraud cases | Order history |

---

## 💡 Benefits

1. **Privacy** - Only verified customers see their orders
2. **Security** - Prevents unauthorized access
3. **User-Friendly** - Simple question/answer system
4. **Flexible** - Failed verification doesn't block shopping

---

**Authentication system is now active!** 🔐✨
