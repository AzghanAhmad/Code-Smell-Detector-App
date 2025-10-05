import unittest
import datetime
from SmellyCode import LibraryManager, ReportGenerator, calculate_fine_for_loan


class TestLibraryManager(unittest.TestCase):
    
    def setUp(self):
        self.library = LibraryManager()
    
    def test_add_book(self):
        """Test adding a book to the library"""
        book = self.library.add_book(
            "Python Programming", 
            "John Doe", 
            "978-0-123456-78-9",
            "Programming",
            2023,
            "Tech Press",
            350,
            "English"
        )
        self.assertEqual(len(self.library.books), 1)
        self.assertEqual(book['title'], "Python Programming")
        self.assertTrue(book['available'])
    
    def test_register_member(self):
        """Test member registration"""
        member = self.library.register_member(
            "Alice Smith",
            "alice@example.com",
            "555-1234",
            "123 Main St",
            "Springfield",
            "12345",
            "basic"
        )
        self.assertEqual(len(self.library.members), 1)
        self.assertEqual(member['name'], "Alice Smith")
        self.assertTrue(member['active'])
    
    def test_successful_loan(self):
        """Test successful book loan process"""
        self.library.add_book("Data Science", "Jane Doe", "978-1-234567-89-0",
                             "Science", 2022, "Data Press", 400, "English")
        member = self.library.register_member("Bob Johnson", "bob@example.com",
                                              "555-5678", "456 Oak Ave", "Chicago",
                                              "60601", "premium")
        
        result = self.library.process_loan_and_update_records_with_full_validation(
            member['id'], "978-1-234567-89-0"
        )
        
        self.assertTrue(result['success'])
        self.assertEqual(len(self.library.loans), 1)
        self.assertFalse(self.library.books[0]['available'])
    
    def test_loan_limit_exceeded(self):
        """Test that loan limit is enforced"""
        member = self.library.register_member("Charlie Brown", "charlie@example.com",
                                              "555-9999", "789 Elm St", "Boston",
                                              "02101", "basic")
        
        # Add 6 books
        for i in range(6):
            self.library.add_book(f"Book {i}", "Author", f"ISBN-{i}",
                                 "Fiction", 2020, "Publisher", 200, "English")
        
        # Loan 5 books (should succeed)
        for i in range(5):
            result = self.library.process_loan_and_update_records_with_full_validation(
                member['id'], f"ISBN-{i}"
            )
            self.assertTrue(result['success'])
        
        # 6th loan should fail
        result = self.library.process_loan_and_update_records_with_full_validation(
            member['id'], "ISBN-5"
        )
        self.assertFalse(result['success'])
        self.assertIn('maximum loan limit', result['error'])
    
    def test_book_not_available(self):
        """Test borrowing unavailable book"""
        self.library.add_book("Unavailable Book", "Author", "ISBN-UNAVAIL",
                             "Fiction", 2020, "Publisher", 200, "English")
        self.library.books[0]['available'] = False
        
        member = self.library.register_member("David Lee", "david@example.com",
                                              "555-1111", "321 Pine St", "Seattle",
                                              "98101", "basic")
        
        result = self.library.process_loan_and_update_records_with_full_validation(
            member['id'], "ISBN-UNAVAIL"
        )
        self.assertFalse(result['success'])
        self.assertIn('not available', result['error'])
    
    def test_report_generator_member_report(self):
        """Test member report generation"""
        member = self.library.register_member("Eve Wilson", "eve@example.com",
                                              "555-2222", "654 Birch Rd", "Portland",
                                              "97201", "premium")
        
        report_gen = ReportGenerator(self.library)
        report = report_gen.generate_member_report()
        
        self.assertEqual(len(report), 1)
        self.assertIn("Eve Wilson", report[0])
    
    def test_report_generator_book_report(self):
        """Test book availability report"""
        self.library.add_book("Book 1", "Author 1", "ISBN-1",
                             "Fiction", 2020, "Publisher", 200, "English")
        self.library.add_book("Book 2", "Author 2", "ISBN-2",
                             "Science", 2021, "Publisher", 300, "English")
        
        report_gen = ReportGenerator(self.library)
        report = report_gen.generate_book_report()
        
        self.assertIn("Available: 2", report)
        self.assertIn("Borrowed: 0", report)
    
    def test_calculate_fine_function(self):
        """Test the fine calculation helper function"""
        loan_date = datetime.datetime(2024, 1, 1)
        return_date = datetime.datetime(2024, 1, 20)  # 5 days overdue
        
        fine = calculate_fine_for_loan(loan_date, return_date)
        self.assertEqual(fine, 12.5)  # 5 days * 2.5


if __name__ == '__main__':
    unittest.main()