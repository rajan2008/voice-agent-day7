import sqlite3
import json
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

@dataclass
class FraudCase:
    """Database fraud case structure"""
    id: str
    userName: str
    securityIdentifier: str
    cardEnding: str
    cardType: str
    transactionName: str
    transactionAmount: str
    transactionTime: str
    transactionLocation: str
    transactionCategory: str
    transactionSource: str
    status: str
    securityQuestion: str
    securityAnswer: str
    createdAt: str
    outcome: Optional[str] = None
    outcomeNote: Optional[str] = None

class FraudDatabase:
    def __init__(self, db_path: str = "fraud_cases.db"):
        self.db_path = db_path
        self.init_database()
        self.populate_sample_data()
    
    def init_database(self):
        """Initialize the SQLite database with fraud cases table"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fraud_cases (
                id TEXT PRIMARY KEY,
                userName TEXT NOT NULL,
                securityIdentifier TEXT NOT NULL,
                cardEnding TEXT NOT NULL,
                cardType TEXT NOT NULL,
                transactionName TEXT NOT NULL,
                transactionAmount TEXT NOT NULL,
                transactionTime TEXT NOT NULL,
                transactionLocation TEXT NOT NULL,
                transactionCategory TEXT NOT NULL,
                transactionSource TEXT NOT NULL,
                status TEXT NOT NULL,
                securityQuestion TEXT NOT NULL,
                securityAnswer TEXT NOT NULL,
                createdAt TEXT NOT NULL,
                outcome TEXT,
                outcomeNote TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def populate_sample_data(self):
        """Populate database with sample fraud cases"""
        sample_cases = [
            {
                "id": "FC001",
                "userName": "John Smith",
                "securityIdentifier": "12345",
                "cardEnding": "4242",
                "cardType": "Visa",
                "transactionName": "ABC Industry",
                "transactionAmount": "$299.99",
                "transactionTime": "December 15, 2024 at 3:45 PM",
                "transactionLocation": "Online - China",
                "transactionCategory": "e-commerce",
                "transactionSource": "alibaba.com",
                "status": "pending_review",
                "securityQuestion": "What is your mother's maiden name?",
                "securityAnswer": "Johnson",
                "createdAt": "2024-12-15 15:45:00"
            },
            {
                "id": "FC002",
                "userName": "Sarah Wilson",
                "securityIdentifier": "67890",
                "cardEnding": "8765",
                "cardType": "Mastercard",
                "transactionName": "Luxury Watches Co",
                "transactionAmount": "$1,299.00",
                "transactionTime": "December 15, 2024 at 11:20 AM",
                "transactionLocation": "New York, NY",
                "transactionCategory": "retail",
                "transactionSource": "luxurywatches.net",
                "status": "pending_review",
                "securityQuestion": "What city were you born in?",
                "securityAnswer": "Chicago",
                "createdAt": "2024-12-15 11:20:00"
            },
            {
                "id": "FC003",
                "userName": "Mike Johnson",
                "securityIdentifier": "54321",
                "cardEnding": "1234",
                "cardType": "Visa",
                "transactionName": "Tech Gadgets Store",
                "transactionAmount": "$599.50",
                "transactionTime": "December 15, 2024 at 9:15 AM",
                "transactionLocation": "Los Angeles, CA",
                "transactionCategory": "electronics",
                "transactionSource": "techgadgets.com",
                "status": "pending_review",
                "securityQuestion": "What was your first pet's name?",
                "securityAnswer": "Buddy",
                "createdAt": "2024-12-15 09:15:00"
            }
        ]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM fraud_cases")
        count = cursor.fetchone()[0]
        
        if count == 0:
            for case in sample_cases:
                cursor.execute("""
                    INSERT INTO fraud_cases (
                        id, userName, securityIdentifier, cardEnding, cardType,
                        transactionName, transactionAmount, transactionTime, transactionLocation,
                        transactionCategory, transactionSource, status, securityQuestion,
                        securityAnswer, createdAt, outcome, outcomeNote
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    case["id"], case["userName"], case["securityIdentifier"],
                    case["cardEnding"], case["cardType"], case["transactionName"],
                    case["transactionAmount"], case["transactionTime"], case["transactionLocation"],
                    case["transactionCategory"], case["transactionSource"], case["status"],
                    case["securityQuestion"], case["securityAnswer"], case["createdAt"],
                    None, None
                ))
            
            conn.commit()
            print(f"✅ Populated database with {len(sample_cases)} sample fraud cases")
        
        conn.close()
    
    def get_all_fraud_cases(self) -> List[FraudCase]:
        """Get all fraud cases from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM fraud_cases")
        rows = cursor.fetchall()
        
        cases = []
        for row in rows:
            cases.append(FraudCase(
                id=row[0], userName=row[1], securityIdentifier=row[2],
                cardEnding=row[3], cardType=row[4], transactionName=row[5],
                transactionAmount=row[6], transactionTime=row[7], transactionLocation=row[8],
                transactionCategory=row[9], transactionSource=row[10], status=row[11],
                securityQuestion=row[12], securityAnswer=row[13], createdAt=row[14],
                outcome=row[15], outcomeNote=row[16]
            ))
        
        conn.close()
        return cases
    
    def get_fraud_case_by_card(self, card_ending: str) -> Optional[FraudCase]:
        """Get fraud case by card ending digits"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM fraud_cases WHERE cardEnding = ?", (card_ending,))
        row = cursor.fetchone()
        
        if row:
            case = FraudCase(
                id=row[0], userName=row[1], securityIdentifier=row[2],
                cardEnding=row[3], cardType=row[4], transactionName=row[5],
                transactionAmount=row[6], transactionTime=row[7], transactionLocation=row[8],
                transactionCategory=row[9], transactionSource=row[10], status=row[11],
                securityQuestion=row[12], securityAnswer=row[13], createdAt=row[14],
                outcome=row[15], outcomeNote=row[16]
            )
            conn.close()
            return case
        
        conn.close()
        return None
    
    def update_fraud_case_status(self, case_id: str, status: str, outcome: str, outcome_note: str) -> bool:
        """Update fraud case status and outcome"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE fraud_cases 
                SET status = ?, outcome = ?, outcomeNote = ?
                WHERE id = ?
            """, (status, outcome, outcome_note, case_id))
            
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
        except Exception as e:
            print(f"Error updating fraud case: {e}")
            return False