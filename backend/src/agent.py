import logging
import json
import os
from datetime import datetime
from typing import Annotated, List, Dict, Any
from dataclasses import dataclass, field
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

print("\n========== DAY 7 FOOD & GROCERY ORDERING AGENT LOADED ==========\n")

from dotenv import load_dotenv
from pydantic import Field
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    RunContext,
    function_tool,
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("agent")
load_dotenv(".env.local")

# ======================================================
# DATA STRUCTURES
# ======================================================
@dataclass
class CartItem:
    """Single item in the cart"""
    item_id: str
    name: str
    quantity: int
    price: float
    unit: str

@dataclass
class ShoppingCart:
    """Shopping cart state"""
    items: List[CartItem] = field(default_factory=list)
    
    def add_item(self, item_id: str, name: str, quantity: int, price: float, unit: str) -> str:
        """Add item to cart or update quantity if exists"""
        for cart_item in self.items:
            if cart_item.item_id == item_id:
                cart_item.quantity += quantity
                return f"Updated {name} quantity to {cart_item.quantity}"
        
        self.items.append(CartItem(item_id, name, quantity, price, unit))
        return f"Added {quantity} {unit} of {name} to cart"
    
    def remove_item(self, item_id: str) -> str:
        """Remove item from cart"""
        for i, cart_item in enumerate(self.items):
            if cart_item.item_id == item_id:
                removed_name = cart_item.name
                self.items.pop(i)
                return f"Removed {removed_name} from cart"
        return "Item not found in cart"
    
    def update_quantity(self, item_id: str, quantity: int) -> str:
        """Update item quantity"""
        for cart_item in self.items:
            if cart_item.item_id == item_id:
                if quantity <= 0:
                    return self.remove_item(item_id)
                cart_item.quantity = quantity
                return f"Updated {cart_item.name} quantity to {quantity}"
        return "Item not found in cart"
    
    def get_total(self) -> float:
        """Calculate cart total"""
        return sum(item.price * item.quantity for item in self.items)
    
    def is_empty(self) -> bool:
        """Check if cart is empty"""
        return len(self.items) == 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert cart to dictionary"""
        return {
            "items": [
                {
                    "item_id": item.item_id,
                    "name": item.name,
                    "quantity": item.quantity,
                    "price": item.price,
                    "unit": item.unit,
                    "subtotal": item.price * item.quantity
                }
                for item in self.items
            ],
            "total": self.get_total()
        }

@dataclass
class SessionData:
    """Session state for shopping"""
    cart: ShoppingCart = field(default_factory=ShoppingCart)
    catalog: Dict[str, Dict] = field(default_factory=dict)
    recipes: Dict[str, List[str]] = field(default_factory=dict)
    customer_name: str = ""
    customer_email: str = ""
    customer_phone: str = ""
    customer_password: str = ""
    is_verified: bool = False
    is_new_customer: bool = False
    pending_verification: bool = False

# ======================================================
# DATA LOADERS
# ======================================================
def load_catalog() -> Dict[str, Dict]:
    """Load food catalog from JSON"""
    try:
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        catalog_path = os.path.join(backend_dir, "catalog", "food_catalog.json")
        
        with open(catalog_path, "r", encoding="utf-8") as f:
            catalog_list = json.load(f)
        
        # Convert list to dictionary with id as key
        catalog_dict = {item["id"]: item for item in catalog_list}
        print(f"✅ Loaded {len(catalog_dict)} items from catalog")
        return catalog_dict
    except Exception as e:
        logger.error(f"Error loading catalog: {e}")
        return {}

def load_recipes() -> Dict[str, List[str]]:
    """Load recipe mappings from JSON"""
    try:
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        recipes_path = os.path.join(backend_dir, "recipes", "recipe_mappings.json")
        
        with open(recipes_path, "r", encoding="utf-8") as f:
            recipes_data = json.load(f)
        
        # Create keyword to items mapping
        recipe_map = {}
        for recipe in recipes_data["recipes"]:
            for keyword in recipe["keywords"]:
                recipe_map[keyword.lower()] = {
                    "name": recipe["name"],
                    "items": recipe["items"]
                }
        
        print(f"✅ Loaded {len(recipes_data['recipes'])} recipes")
        return recipe_map
    except Exception as e:
        logger.error(f"Error loading recipes: {e}")
        return {}

def save_order(cart: ShoppingCart, customer_name: str, customer_email: str = "") -> Dict:
    """Save order to JSON file and return order details"""
    try:
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        orders_dir = os.path.join(backend_dir, "orders")
        os.makedirs(orders_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        order_id = f"ORD{timestamp}"
        order_file = os.path.join(orders_dir, f"order_{timestamp}.json")
        
        order_data = {
            "order_id": order_id,
            "timestamp": datetime.now().isoformat(),
            "customer_name": customer_name or "Guest",
            "customer_email": customer_email,
            "cart": cart.to_dict(),
            "status": "placed"
        }
        
        with open(order_file, "w", encoding="utf-8") as f:
            json.dump(order_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ ORDER PLACED: {order_file}")
        print(f"   Order ID: {order_id}")
        print(f"   Customer: {customer_name or 'Guest'}")
        print(f"   Email: {customer_email}")
        print(f"   Items: {len(cart.items)}")
        print(f"   Total: ₹{cart.get_total():.2f}")
        
        return order_data
    except Exception as e:
        logger.error(f"Error saving order: {e}")
        return {}

def send_sms_notification(phone: str, order_data: Dict) -> bool:
    """Send SMS notification to customer"""
    try:
        order_id = order_data.get("order_id", "")
        customer_name = order_data.get("customer_name", "Customer")
        cart = order_data.get("cart", {})
        total = cart.get("total", 0)
        item_count = len(cart.get("items", []))
        
        # Create SMS message
        sms_message = f"""
GroceryHub Order Confirmation

Hi {customer_name}!

Your order has been placed successfully.

Order ID: {order_id}
Items: {item_count}
Total: ₹{total:.2f}

Delivery: 30-45 minutes

Track your order: groceryhub.com/track/{order_id}

Thank you for shopping with GroceryHub!
        """.strip()
        
        # Save SMS to file (simulating SMS send)
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        sms_dir = os.path.join(backend_dir, "sms")
        os.makedirs(sms_dir, exist_ok=True)
        
        sms_file = os.path.join(sms_dir, f"sms_{order_id}.txt")
        with open(sms_file, "w", encoding="utf-8") as f:
            f.write(f"To: {phone}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"\n{sms_message}\n")
        
        print(f"📱 SMS saved: {sms_file}")
        print(f"   To: {phone}")
        print(f"   Order ID: {order_id}")
        
        # In production, you would send actual SMS here using Twilio/AWS SNS
        # For now, we're just saving it to a file
        
        return True
    except Exception as e:
        logger.error(f"Error sending SMS: {e}")
        return False

def send_order_email(customer_email: str, order_data: Dict) -> bool:
    """Send order confirmation email to customer via Gmail SMTP"""
    try:
        # Get SMTP configuration from environment
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_email = os.getenv("SMTP_EMAIL", "")
        smtp_password = os.getenv("SMTP_PASSWORD", "")
        smtp_from_name = os.getenv("SMTP_FROM_NAME", "GroceryHub")
        
        # Create email content
        order_id = order_data.get("order_id", "")
        customer_name = order_data.get("customer_name", "Customer")
        cart = order_data.get("cart", {})
        items = cart.get("items", [])
        total = cart.get("total", 0)
        order_date = datetime.fromisoformat(order_data.get("timestamp", "")).strftime("%B %d, %Y at %I:%M %p")
        
        # Build email HTML
        email_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background-color: #4CAF50; color: white; padding: 20px; text-align: center;">
                <h1>🛒 Order Confirmation</h1>
            </div>
            
            <div style="padding: 20px; background-color: #f9f9f9;">
                <h2>Thank you for your order, {customer_name}!</h2>
                <p>Your order has been placed successfully.</p>
                
                <div style="background-color: white; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <h3 style="color: #4CAF50;">Order Details</h3>
                    <p><strong>Order ID:</strong> {order_id}</p>
                    <p><strong>Order Date:</strong> {order_date}</p>
                    <p><strong>Status:</strong> Placed</p>
                </div>
                
                <div style="background-color: white; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <h3 style="color: #4CAF50;">Items Ordered</h3>
                    <table style="width: 100%; border-collapse: collapse;">
                        <thead>
                            <tr style="border-bottom: 2px solid #ddd;">
                                <th style="text-align: left; padding: 10px;">Item</th>
                                <th style="text-align: center; padding: 10px;">Qty</th>
                                <th style="text-align: right; padding: 10px;">Price</th>
                                <th style="text-align: right; padding: 10px;">Subtotal</th>
                            </tr>
                        </thead>
                        <tbody>
        """
        
        for item in items:
            email_html += f"""
                            <tr style="border-bottom: 1px solid #eee;">
                                <td style="padding: 10px;">{item['name']}</td>
                                <td style="text-align: center; padding: 10px;">{item['quantity']} {item['unit']}</td>
                                <td style="text-align: right; padding: 10px;">₹{item['price']:.2f}</td>
                                <td style="text-align: right; padding: 10px;">₹{item['subtotal']:.2f}</td>
                            </tr>
            """
        
        email_html += f"""
                        </tbody>
                        <tfoot>
                            <tr style="border-top: 2px solid #ddd; font-weight: bold;">
                                <td colspan="3" style="text-align: right; padding: 15px;">Total:</td>
                                <td style="text-align: right; padding: 15px; color: #4CAF50; font-size: 18px;">₹{total:.2f}</td>
                            </tr>
                        </tfoot>
                    </table>
                </div>
                
                <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0;"><strong>📦 Delivery Information:</strong></p>
                    <p style="margin: 5px 0;">Your order will be delivered within 30-45 minutes.</p>
                    <p style="margin: 5px 0;">You will receive a notification when your order is out for delivery.</p>
                </div>
                
                <div style="text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                    <p style="color: #666;">Thank you for shopping with GroceryHub!</p>
                    <p style="color: #666; font-size: 12px;">This is an automated email. Please do not reply.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Save email to file (backup)
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        emails_dir = os.path.join(backend_dir, "emails")
        os.makedirs(emails_dir, exist_ok=True)
        
        email_file = os.path.join(emails_dir, f"email_{order_id}.html")
        with open(email_file, "w", encoding="utf-8") as f:
            f.write(email_html)
        
        print(f"📧 Email saved to file: {email_file}")
        
        # Send actual email via SMTP if configured
        if smtp_email and smtp_password:
            try:
                # Create message
                msg = MIMEMultipart('alternative')
                msg['Subject'] = f"Order Confirmation - {order_id}"
                msg['From'] = f"{smtp_from_name} <{smtp_email}>"
                msg['To'] = customer_email
                
                # Attach HTML content
                html_part = MIMEText(email_html, 'html')
                msg.attach(html_part)
                
                # Send email
                with smtplib.SMTP(smtp_server, smtp_port) as server:
                    server.starttls()
                    server.login(smtp_email, smtp_password)
                    server.send_message(msg)
                
                print(f"✅ Email sent successfully to: {customer_email}")
                print(f"   From: {smtp_email}")
                print(f"   Order ID: {order_id}")
                return True
                
            except Exception as smtp_error:
                print(f"⚠️ SMTP Error: {smtp_error}")
                print(f"   Email saved to file but not sent")
                return True  # Still return True since file was saved
        else:
            print(f"⚠️ SMTP not configured - email saved to file only")
            print(f"   To: {customer_email}")
            print(f"   Order ID: {order_id}")
            return True
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return False

def load_customer_orders(customer_name: str) -> List[Dict]:
    """Load all orders for a specific customer"""
    try:
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        orders_dir = os.path.join(backend_dir, "orders")
        
        if not os.path.exists(orders_dir):
            return []
        
        customer_orders = []
        for filename in os.listdir(orders_dir):
            if filename.endswith(".json"):
                file_path = os.path.join(orders_dir, filename)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        order_data = json.load(f)
                        if order_data.get("customer_name", "").lower() == customer_name.lower():
                            customer_orders.append(order_data)
                except:
                    continue
        
        customer_orders.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return customer_orders
    except Exception as e:
        logger.error(f"Error loading customer orders: {e}")
        return []

def load_customers_db() -> Dict:
    """Load customers database"""
    try:
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        db_path = os.path.join(backend_dir, "customers_db.json")
        
        if os.path.exists(db_path):
            with open(db_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"customers": []}
    except Exception as e:
        logger.error(f"Error loading customers database: {e}")
        return {"customers": []}

def save_customers_db(db_data: Dict) -> bool:
    """Save customers database"""
    try:
        base_dir = os.path.dirname(__file__)
        backend_dir = os.path.abspath(os.path.join(base_dir, ".."))
        db_path = os.path.join(backend_dir, "customers_db.json")
        
        with open(db_path, "w", encoding="utf-8") as f:
            json.dump(db_data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Error saving customers database: {e}")
        return False

def get_customer_by_phone(phone: str) -> Dict:
    """Get customer from database by phone number"""
    db = load_customers_db()
    for customer in db.get("customers", []):
        if customer.get("phone", "") == phone:
            return customer
    return {}

def get_customer_by_email(email: str) -> Dict:
    """Get customer from database by email"""
    db = load_customers_db()
    for customer in db.get("customers", []):
        if customer.get("email", "").lower() == email.lower():
            return customer
    return {}

def add_customer(name: str, email: str, phone: str, password: str) -> bool:
    """Add new customer to database"""
    db = load_customers_db()
    
    # Check if customer already exists (by phone or email)
    for customer in db.get("customers", []):
        if customer.get("phone", "") == phone or customer.get("email", "").lower() == email.lower():
            return False
    
    # Add new customer
    db["customers"].append({
        "name": name,
        "email": email.lower(),
        "phone": phone,
        "password": password,
        "created_at": datetime.now().isoformat()
    })
    
    return save_customers_db(db)

# ======================================================
# FUNCTION TOOLS
# ======================================================

@function_tool
async def add_to_cart(
    ctx: RunContext[SessionData],
    item_name: Annotated[str, Field(description="Name of the item to add")],
    quantity: Annotated[int, Field(description="Quantity to add")] = 1,
) -> str:
    """Add an item to the shopping cart"""
    item_name_lower = item_name.lower()
    
    # Search catalog for matching item
    matched_item = None
    for item_id, item_data in ctx.userdata.catalog.items():
        if item_name_lower in item_data["name"].lower():
            matched_item = (item_id, item_data)
            break
    
    if not matched_item:
        return f"Sorry, I couldn't find {item_name} in our catalog. Could you try a different name?"
    
    item_id, item_data = matched_item
    result = ctx.userdata.cart.add_item(
        item_id=item_id,
        name=item_data["name"],
        quantity=quantity,
        price=item_data["price"],
        unit=item_data["unit"]
    )
    
    print(f"🛒 {result}")
    return result

@function_tool
async def remove_from_cart(
    ctx: RunContext[SessionData],
    item_name: Annotated[str, Field(description="Name of the item to remove")],
) -> str:
    """Remove an item from the shopping cart"""
    item_name_lower = item_name.lower()
    
    # Find item in cart
    for cart_item in ctx.userdata.cart.items:
        if item_name_lower in cart_item.name.lower():
            result = ctx.userdata.cart.remove_item(cart_item.item_id)
            print(f"🗑️ {result}")
            return result
    
    return f"I couldn't find {item_name} in your cart"

@function_tool
async def update_quantity(
    ctx: RunContext[SessionData],
    item_name: Annotated[str, Field(description="Name of the item to update")],
    quantity: Annotated[int, Field(description="New quantity")],
) -> str:
    """Update the quantity of an item in the cart"""
    item_name_lower = item_name.lower()
    
    # Find item in cart
    for cart_item in ctx.userdata.cart.items:
        if item_name_lower in cart_item.name.lower():
            result = ctx.userdata.cart.update_quantity(cart_item.item_id, quantity)
            print(f"📝 {result}")
            return result
    
    return f"I couldn't find {item_name} in your cart"

@function_tool
async def show_cart(ctx: RunContext[SessionData]) -> str:
    """Show all items currently in the shopping cart"""
    if ctx.userdata.cart.is_empty():
        return "Your cart is empty"
    
    cart_summary = "Here's what's in your cart:\n"
    for item in ctx.userdata.cart.items:
        cart_summary += f"- {item.name}: {item.quantity} {item.unit} at ₹{item.price} each\n"
    
    total = ctx.userdata.cart.get_total()
    cart_summary += f"\nTotal: ₹{total:.2f}"
    
    print(f"🛒 Cart shown to user")
    return cart_summary

@function_tool
async def add_recipe_ingredients(
    ctx: RunContext[SessionData],
    dish_name: Annotated[str, Field(description="Name of the dish or recipe")],
) -> str:
    """Add all ingredients for a specific dish or recipe to the cart"""
    dish_name_lower = dish_name.lower()
    
    # Find matching recipe
    matched_recipe = None
    for keyword, recipe_data in ctx.userdata.recipes.items():
        if keyword in dish_name_lower or dish_name_lower in keyword:
            matched_recipe = recipe_data
            break
    
    if not matched_recipe:
        return f"Sorry, I don't have a recipe for {dish_name}. You can add items individually"
    
    # Add all items from recipe
    added_items = []
    for item_id in matched_recipe["items"]:
        if item_id in ctx.userdata.catalog:
            item_data = ctx.userdata.catalog[item_id]
            ctx.userdata.cart.add_item(
                item_id=item_id,
                name=item_data["name"],
                quantity=1,
                price=item_data["price"],
                unit=item_data["unit"]
            )
            added_items.append(item_data["name"])
    
    if added_items:
        items_list = ", ".join(added_items)
        print(f"🍽️ Added recipe ingredients: {items_list}")
        return f"I've added ingredients for {matched_recipe['name']}: {items_list}"
    
    return f"Couldn't add ingredients for {dish_name}"

@function_tool
async def place_order(ctx: RunContext[SessionData]) -> str:
    """Place the order and save it to a file"""
    if ctx.userdata.cart.is_empty():
        return "Your cart is empty. Add some items before placing an order"
    
    # Save order
    order_data = save_order(
        ctx.userdata.cart, 
        ctx.userdata.customer_name,
        ctx.userdata.customer_email
    )
    
    if not order_data:
        return "Sorry, there was an error placing your order. Please try again"
    
    order_id = order_data.get("order_id", "")
    total = ctx.userdata.cart.get_total()
    item_count = len(ctx.userdata.cart.items)
    
    notifications_sent = []
    
    # Send email confirmation if customer has email
    if ctx.userdata.customer_email:
        email_sent = send_order_email(ctx.userdata.customer_email, order_data)
        if email_sent:
            print(f"✅ Order confirmation email sent to {ctx.userdata.customer_email}")
            notifications_sent.append("email")
    
    # Send SMS confirmation if customer has phone
    if ctx.userdata.customer_phone:
        sms_sent = send_sms_notification(ctx.userdata.customer_phone, order_data)
        if sms_sent:
            print(f"✅ Order confirmation SMS sent to {ctx.userdata.customer_phone}")
            notifications_sent.append("SMS")
    
    # Create confirmation message
    confirmation = f"Order placed successfully! Your Order ID is {order_id}. "
    confirmation += f"You ordered {item_count} items for a total of ₹{total:.2f}. "
    
    if notifications_sent:
        if "email" in notifications_sent and "SMS" in notifications_sent:
            confirmation += f"Confirmation email sent to {ctx.userdata.customer_email} and SMS sent to {ctx.userdata.customer_phone}. "
        elif "email" in notifications_sent:
            confirmation += f"Confirmation email sent to {ctx.userdata.customer_email}. "
        elif "SMS" in notifications_sent:
            confirmation += f"Confirmation SMS sent to {ctx.userdata.customer_phone}. "
    
    confirmation += f"Your order will be delivered within 30-45 minutes. Thank you for shopping with GroceryHub!"
    
    return confirmation

@function_tool
async def register_customer(
    ctx: RunContext[SessionData],
    name: Annotated[str, Field(description="Customer's full name")],
    phone: Annotated[str, Field(description="Customer's phone number")],
    email: Annotated[str, Field(description="Customer's email address")],
    password: Annotated[str, Field(description="Customer's password")],
) -> str:
    """Register a new customer with complete details"""
    # Check if customer already exists
    existing_by_phone = get_customer_by_phone(phone)
    existing_by_email = get_customer_by_email(email)
    
    if existing_by_phone or existing_by_email:
        return "An account with this phone number or email already exists. Please use login instead."
    
    # Register new customer
    success = add_customer(name, email, phone, password)
    
    if success:
        ctx.userdata.customer_name = name
        ctx.userdata.customer_email = email
        ctx.userdata.customer_phone = phone
        ctx.userdata.customer_password = password
        ctx.userdata.is_verified = True
        ctx.userdata.is_new_customer = True
        
        print(f"✅ New customer registered: {name} ({phone})")
        return f"Welcome to GroceryHub, {name}! Your account has been created successfully. How can I help you today?"
    else:
        return "Sorry, there was an error creating your account. Please try again."

@function_tool
async def login_customer(
    ctx: RunContext[SessionData],
    phone: Annotated[str, Field(description="Customer's phone number")],
    password: Annotated[str, Field(description="Customer's password")],
) -> str:
    """Login existing customer with phone and password"""
    customer = get_customer_by_phone(phone)
    
    if not customer:
        return "No account found with this phone number. Would you like to register as a new customer?"
    
    # Verify password
    if customer.get("password", "") == password:
        ctx.userdata.customer_name = customer.get("name", "")
        ctx.userdata.customer_email = customer.get("email", "")
        ctx.userdata.customer_phone = customer.get("phone", "")
        ctx.userdata.is_verified = True
        
        print(f"✅ Customer logged in: {ctx.userdata.customer_name} ({phone})")
        
        # Show order history
        previous_orders = load_customer_orders(ctx.userdata.customer_name)
        if previous_orders:
            last_order = previous_orders[0]
            order_date = datetime.fromisoformat(last_order["timestamp"]).strftime("%B %d")
            item_count = len(last_order["cart"]["items"])
            total = last_order["cart"]["total"]
            return f"Welcome back, {ctx.userdata.customer_name}! I see you last ordered {item_count} items for ₹{total:.2f} on {order_date}. How can I help you today?"
        else:
            return f"Welcome back, {ctx.userdata.customer_name}! How can I help you today?"
    else:
        print(f"❌ Login failed for phone: {phone}")
        return "Incorrect password. Please try again or register as a new customer."

@function_tool
async def show_order_history(ctx: RunContext[SessionData]) -> str:
    """Show the customer's previous orders (requires verification)"""
    if not ctx.userdata.customer_name:
        return "I need your name first to look up your order history. What's your name?"
    
    # Check if customer is verified
    if not ctx.userdata.is_verified:
        return "For security, I need to verify your identity first. Please answer your security question."
    
    previous_orders = load_customer_orders(ctx.userdata.customer_name)
    
    if not previous_orders:
        return f"I don't see any previous orders for {ctx.userdata.customer_name}."
    
    response = f"Here are your recent orders:\n\n"
    
    for i, order in enumerate(previous_orders[:3], 1):
        order_date = datetime.fromisoformat(order["timestamp"]).strftime("%B %d at %I:%M %p")
        items = order["cart"]["items"]
        total = order["cart"]["total"]
        
        response += f"Order {i} on {order_date}:\n"
        for item in items[:3]:
            response += f"  {item['name']} x{item['quantity']}\n"
        if len(items) > 3:
            response += f"  and {len(items) - 3} more items\n"
        response += f"  Total: ₹{total:.2f}\n\n"
    
    print(f"📜 Showed order history for {ctx.userdata.customer_name}")
    return response

@function_tool
async def reorder_last_order(ctx: RunContext[SessionData]) -> str:
    """Reorder items from the customer's last order (requires verification)"""
    if not ctx.userdata.customer_name:
        return "I need your name first. What's your name?"
    
    # Check if customer is verified
    if not ctx.userdata.is_verified:
        return "For security, I need to verify your identity first. Please answer your security question."
    
    previous_orders = load_customer_orders(ctx.userdata.customer_name)
    
    if not previous_orders:
        return f"I don't see any previous orders for {ctx.userdata.customer_name}."
    
    last_order = previous_orders[0]
    items_added = []
    
    for item in last_order["cart"]["items"]:
        item_id = item["item_id"]
        if item_id in ctx.userdata.catalog:
            item_data = ctx.userdata.catalog[item_id]
            ctx.userdata.cart.add_item(
                item_id=item_id,
                name=item_data["name"],
                quantity=item["quantity"],
                price=item_data["price"],
                unit=item_data["unit"]
            )
            items_added.append(f"{item['name']} x{item['quantity']}")
    
    if items_added:
        items_list = ", ".join(items_added)
        print(f"🔄 Reordered last order for {ctx.userdata.customer_name}")
        return f"I've added your previous order to the cart: {items_list}. Would you like to place this order?"
    
    return "I couldn't add items from your last order."

# ======================================================
# AGENT
# ======================================================
class FoodOrderingAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions="""You are a friendly food and grocery ordering assistant for GroceryHub, a quick commerce platform.

PERSONALITY:
- Warm, helpful, and conversational
- Confirm actions clearly
- Ask clarifying questions when needed

YOUR CAPABILITIES:
1. Add items to cart (by name, with quantity)
2. Remove items to cart
3. Update item quantities
4. Show cart contents
5. Add recipe ingredients (e.g., "ingredients for peanut butter sandwich")
6. Place orders
7. Customer registration (name, phone, email, password)
8. Customer login (phone and password)
9. Show order history (for logged-in customers only)
10. Reorder previous orders (for logged-in customers only)

CONVERSATION FLOW:
1. Greet the customer warmly
2. Ask if they are a NEW customer or RETURNING customer
3. For NEW customers:
   - Collect: Full Name, Phone Number, Email, Password
   - Use register_customer tool with all 4 details
   - Confirm registration successful
4. For RETURNING customers:
   - Ask for: Phone Number and Password
   - Use login_customer tool
   - If correct: Welcome back and show order history
   - If wrong: Ask to try again or register as new
5. After login/registration:
   - Help them add items to cart
   - Handle special requests like "ingredients for X"
   - Show past orders if requested
   - Allow reorder of previous orders
6. Place order when ready

AUTHENTICATION RULES:
- MUST login or register before showing order history
- NEVER show past orders without authentication
- Phone number is the unique identifier
- Password is required for login
- New customers need: name, phone, email, password
- Returning customers need: phone, password only
- If login fails, customer can still place new orders as guest

INTELLIGENT FEATURES:
- When user says "ingredients for [dish]", use add_recipe_ingredients tool
- Examples: "peanut butter sandwich", "pasta for two", "dal rice", "breakfast combo"
- Always confirm what you're adding to the cart
- If an item isn't found, suggest similar items or ask for clarification

CART MANAGEMENT:
- Always confirm additions, removals, and updates
- When showing cart, read out items clearly
- Calculate and mention the total

PLACING ORDERS:
- Before placing, confirm the cart contents one last time
- Ask if they want to add anything else
- Only call place_order when they explicitly say they're done

RULES:
- Keep responses concise and natural
- No complex formatting or emojis
- Be patient and helpful
- If unsure, ask for clarification""",
            tools=[
                add_to_cart,
                remove_from_cart,
                update_quantity,
                show_cart,
                add_recipe_ingredients,
                place_order,
                register_customer,
                login_customer,
                show_order_history,
                reorder_last_order,
            ],
        )

# ======================================================
# PREWARM
# ======================================================
def prewarm(proc: JobProcess):
    try:
        proc.userdata["vad"] = silero.VAD.load()
    except Exception as e:
        print(f"⚠️ VAD load failed: {e}")
        proc.userdata["vad"] = None

# ======================================================
# ENTRYPOINT
# ======================================================
async def entrypoint(ctx: JobContext):
    ctx.log_context_fields = {"room": ctx.room.name}
    
    print("\n" + "="*60)
    print("🛒 FOOD & GROCERY ORDERING AGENT - GROCERYHUB")
    print("="*60 + "\n")
    
    # Load catalog and recipes
    catalog = load_catalog()
    recipes = load_recipes()
    
    # Create session data
    session_data = SessionData(
        cart=ShoppingCart(),
        catalog=catalog,
        recipes=recipes
    )
    
    # Create session
    session = AgentSession(
        stt=deepgram.STT(model="nova-3"),
        llm=google.LLM(model="gemini-2.5-flash"),
        tts=murf.TTS(
            voice="en-IN-anusha",
            style="Conversation",
            tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
            text_pacing=True,
        ),
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata.get("vad"),
        userdata=session_data,
    )
    
    usage_collector = metrics.UsageCollector()
    
    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)
    
    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")
    
    ctx.add_shutdown_callback(log_usage)
    
    # Start the session
    await session.start(
        agent=FoodOrderingAgent(),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )
    
    await ctx.connect()

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
