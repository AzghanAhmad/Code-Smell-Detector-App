"""
Library Management System - Intentionally Smelly Code
This system manages books, members, and borrowing operations.
"""

import datetime
from typing import List, Dict


class LibraryManager:
    """
    GOD CLASS - Handles everything: books, members, loans, reports, notifications
    """
    def __init__(self):
        self.books = []
        self.members = []
        self.loans = []
        self.overdue_notifications = []
        self.statistics = {}
        
    def add_book(self, title, author, isbn, category, year, publisher, pages, language):
        """LARGE PARAMETER LIST - 8 parameters"""
        book = {
            'title': title,
            'author': author,
            'isbn': isbn,
            'category': category,
            'year': year,
            'publisher': publisher,
            'pages': pages,
            'language': language,
            'available': True
        }
        self.books.append(book)
        return book
    
    def register_member(self, name, email, phone, address, city, zipcode, membership_type):
        """LARGE PARAMETER LIST - 7 parameters"""
        member = {
            'id': len(self.members) + 1,
            'name': name,
            'email': email,
            'phone': phone,
            'address': address,
            'city': city,
            'zipcode': zipcode,
            'membership_type': membership_type,
            'join_date': datetime.datetime.now(),
            'active': True
        }
        self.members.append(member)
        return member
    
    def process_loan_and_update_records_with_full_validation(self, member_id, isbn):
        """
        LONG METHOD - Processes a book loan with extensive validation and updates
        MAGIC NUMBERS throughout (14, 3, 5, 30, etc.)
        """
        # Find member
        member = None
        for m in self.members:
            if m['id'] == member_id:
                member = m
                break
        
        if not member:
            return {'success': False, 'error': 'Member not found'}
        
        if not member['active']:
            return {'success': False, 'error': 'Member account is inactive'}
        
        # Check loan limit - MAGIC NUMBER 5
        member_loans = [l for l in self.loans if l['member_id'] == member_id and not l['returned']]
        if len(member_loans) >= 5:
            return {'success': False, 'error': 'Member has reached maximum loan limit'}
        
        # Find book
        book = None
        for b in self.books:
            if b['isbn'] == isbn:
                book = b
                break
        
        if not book:
            return {'success': False, 'error': 'Book not found'}
        
        if not book['available']:
            return {'success': False, 'error': 'Book is not available'}
        
        # Check if member has overdue books - MAGIC NUMBER 14
        for loan in member_loans:
            days_diff = (datetime.datetime.now() - loan['loan_date']).days
            if days_diff > 14 and not loan['returned']:
                return {'success': False, 'error': 'Member has overdue books'}
        
        # Calculate due date based on membership type - MAGIC NUMBERS 14, 21, 30
        if member['membership_type'] == 'basic':
            due_days = 14
        elif member['membership_type'] == 'premium':
            due_days = 30
        else:
            due_days = 21
        
        due_date = datetime.datetime.now() + datetime.timedelta(days=due_days)
        
        # Create loan record
        loan = {
            'id': len(self.loans) + 1,
            'member_id': member_id,
            'isbn': isbn,
            'loan_date': datetime.datetime.now(),
            'due_date': due_date,
            'returned': False,
            'return_date': None
        }
        
        self.loans.append(loan)
        book['available'] = False
        
        # Update statistics - MAGIC NUMBER 3
        if member['membership_type'] not in self.statistics:
            self.statistics[member['membership_type']] = 0
        self.statistics[member['membership_type']] += 1
        
        # Send notification if member has more than 3 active loans - MAGIC NUMBER 3
        if len(member_loans) + 1 > 3:
            notification = f"Dear {member['name']}, you now have {len(member_loans) + 1} active loans."
            self.overdue_notifications.append(notification)
        
        return {'success': True, 'loan': loan}
    
    def check_and_send_overdue_notifications_with_calculations(self):
        """
        LONG METHOD - Checks overdue loans and sends notifications
        DUPLICATED CODE - Similar iteration pattern as process_loan
        MAGIC NUMBERS - 14, 7, 2.5
        """
        current_date = datetime.datetime.now()
        overdue_loans = []
        
        # Find all overdue loans
        for loan in self.loans:
            if not loan['returned']:
                days_diff = (current_date - loan['loan_date']).days
                # MAGIC NUMBER 14
                if days_diff > 14:
                    overdue_loans.append(loan)
        
        # Process each overdue loan
        for loan in overdue_loans:
            # Find member - DUPLICATED CODE from process_loan
            member = None
            for m in self.members:
                if m['id'] == loan['member_id']:
                    member = m
                    break
            
            if member:
                days_overdue = (current_date - loan['due_date']).days
                
                # Calculate fine - MAGIC NUMBERS 2.5, 7
                if days_overdue <= 7:
                    fine = days_overdue * 2.5
                else:
                    fine = (7 * 2.5) + ((days_overdue - 7) * 5.0)
                
                notification = f"Dear {member['name']}, your loan (ID: {loan['id']}) is {days_overdue} days overdue. Fine: ${fine:.2f}"
                self.overdue_notifications.append(notification)
        
        return overdue_loans


class ReportGenerator:
    """
    FEATURE ENVY - This class is overly interested in LibraryManager's data
    """
    def __init__(self, library_manager):
        self.library = library_manager
    
    def generate_member_report(self):
        """FEATURE ENVY - Accesses library's internal data structures directly"""
        report = []
        for member in self.library.members:
            # Calculate member's loan count
            loan_count = 0
            for loan in self.library.loans:
                if loan['member_id'] == member['id']:
                    loan_count += 1
            
            report.append(f"{member['name']}: {loan_count} total loans")
        return report
    
    def generate_book_report(self):
        """FEATURE ENVY - Accesses library's books directly"""
        available = 0
        borrowed = 0
        for book in self.library.books:
            if book['available']:
                available += 1
            else:
                borrowed += 1
        return f"Available: {available}, Borrowed: {borrowed}"
    
    def generate_overdue_report(self):
        """
        FEATURE ENVY - Manipulates library's loan data
        DUPLICATED CODE - Similar iteration to check_and_send_overdue
        """
        current_date = datetime.datetime.now()
        overdue_count = 0
        
        for loan in self.library.loans:
            if not loan['returned']:
                days_diff = (current_date - loan['loan_date']).days
                # MAGIC NUMBER 14
                if days_diff > 14:
                    overdue_count += 1
        
        return f"Total overdue loans: {overdue_count}"


# Helper function demonstrating DUPLICATED CODE
def calculate_fine_for_loan(loan_date, return_date):
    """DUPLICATED CODE - Similar fine calculation logic as in LibraryManager"""
    days_overdue = (return_date - loan_date).days - 14  # MAGIC NUMBER 14
    
    if days_overdue <= 0:
        return 0.0
    
    # MAGIC NUMBERS 2.5, 7, 5.0
    if days_overdue <= 7:
        fine = days_overdue * 2.5
    else:
        fine = (7 * 2.5) + ((days_overdue - 7) * 5.0)
    
    return fine


#this is the new classess to detect feature envy
# test_feature_envy.py

class Library:
    def __init__(self):
        self.books = []
        self.members = []
    
    def add_book(self, book):
        self.books.append(book)
    
    def find_book(self, title):
        return next((b for b in self.books if b.title == title), None)

class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author
        self.is_available = True

class Member:
    def __init__(self, name, member_id):
        self.name = name
        self.member_id = member_id
        self.borrowed_books = []
    
    # This method shows Feature Envy - it's too interested in Book objects
    def check_book_availability(self, library, book_title):
        # Feature Envy: Multiple accesses to library.books and book attributes
        book = library.find_book(book_title)  # 1st access
        if book:
            status = book.is_available  # 2nd access
            title = book.title          # 3rd access - THRESHOLD REACHED
            author = book.author        # 4th access
            return f"{title} by {author} is {'available' if status else 'borrowed'}"
        return "Book not found"
    
    # This method does NOT show Feature Envy
    def borrow_book(self, library, book_title):
        book = library.find_book(book_title)
        if book and book.is_available:
            self.borrowed_books.append(book)
            book.is_available = False
            return True
        return False

class ReportGenerator:
    def __init__(self, library):
        self.library = library
    
    # This method shows Feature Envy through self.library
    def generate_member_report(self, member):
        # Feature Envy: Multiple accesses to self.library attributes
        total_books = len(self.library.books)           # 1st access
        available_books = sum(1 for b in self.library.books if b.is_available)  # 2nd access
        member_count = len(self.library.members)        # 3rd access - THRESHOLD REACHED
        
        return f"Library stats: {total_books} total, {available_books} available, {member_count} members"
