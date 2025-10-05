# Code Smells Detected in SmellyCode.py

## 1. God Class
**File:** SmellyCode.py  
**Lines:** 12-140  
**Justification:** The `LibraryManager` class handles too many responsibilities including book management, member management, loan processing, notifications, and statistics. It violates the Single Responsibility Principle by managing multiple concerns in one class.

## 2. Long Method
**File:** SmellyCode.py  
**Lines:** 60-125  
**Justification:** The `process_loan_and_update_records_with_full_validation` method is excessively long (65+ lines) and handles multiple concerns including validation, loan processing, statistics updates, and notifications, making it difficult to maintain and test.

## 3. Long Method
**File:** SmellyCode.py  
**Lines:** 128-160  
**Justification:** The `check_and_send_overdue_notifications_with_calculations` method is too long and complex, handling overdue detection, fine calculations, and notification generation in a single method.

## 4. Large Parameter List
**File:** SmellyCode.py  
**Lines:** 44-46  
**Justification:** The `add_book` method takes 8 parameters, making it difficult to use and maintain. This many parameters suggest the method is doing too much or needs a parameter object.

## 5. Large Parameter List
**File:** SmellyCode.py  
**Lines:** 49-51  
**Justification:** The `register_member` method takes 7 parameters, indicating it should be refactored to use a parameter object or builder pattern.

## 6. Magic Numbers
**File:** SmellyCode.py  
**Lines:** 71, 75, 85, 99, 103, 107, 136, 150, 154, 158, 202, 206, 210  
**Justification:** Multiple unexplained numeric literals appear throughout the code (5, 14, 21, 30, 2.5, 7, 5.0) without named constants, reducing code clarity and maintainability.

## 7. Duplicated Code
**File:** SmellyCode.py  
**Lines:** 132-136 & 177-181  
**Justification:** The same iteration pattern for finding overdue loans appears in both `check_and_send_overdue_notifications_with_calculations` and `generate_overdue_report` methods.

## 8. Duplicated Code
**File:** SmellyCode.py  
**Lines:** 150-158 & 202-210  
**Justification:** Identical fine calculation logic exists in both `check_and_send_overdue_notifications_with_calculations` method and `calculate_fine_for_loan` function.

## 9. Feature Envy
**File:** SmellyCode.py  
**Lines:** 168-172  
**Justification:** The `ReportGenerator` class excessively accesses `LibraryManager`'s internal data structures (`members`, `loans`, `books`) instead of using proper encapsulation, showing it's more interested in another class's data.

## 10. Feature Envy
**File:** SmellyCode.py  
**Lines:** 246-254  
**Justification:** The `check_book_availability` method in `Member` class makes multiple direct accesses to `Book` object attributes (`is_available`, `title`, `author`) instead of delegating behavior to the `Book` class.

## 11. Feature Envy
**File:** SmellyCode.py  
**Lines:** 270-276  
**Justification:** The `generate_member_report` method in the second `ReportGenerator` class directly accesses multiple attributes of the `Library` object (`books`, `members`) rather than using proper data access methods.