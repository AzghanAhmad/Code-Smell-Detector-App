"""
Calculator Module - Contains intentionally smelly code for testing
"""

class Calculator:
    """
    GOD CLASS - Handles all calculator operations and history
    """
    
    def __init__(self):
        self.history = []
        self.memory = 0
        self.settings = {}
        self.user_preferences = {}
        self.conversion_rates = {}
        
    def calculate_expression_with_validation_and_history(self, expression, user_id, timestamp, validate=True, save_history=True, update_stats=True):
        """
        LARGE PARAMETER LIST
        MAGIC NUMBERS throughout
        """
        # Validate expression
        if validate:
            if len(expression) > 100:  # MAGIC NUMBER
                return None
            
            # Check for dangerous characters
            dangerous_chars = ['import', 'exec', 'eval', '__']
            for char in dangerous_chars:
                if char in expression:
                    return None
        
        try:
            # MAGIC NUMBER 1000 - maximum result limit
            result = eval(expression)
            if abs(result) > 1000:
                return None
                
        except:
            return None
        
        # Save to history
        if save_history:
            history_entry = {
                'expression': expression,
                'result': result,
                'user_id': user_id,
                'timestamp': timestamp,
                'type': 'calculation'
            }
            self.history.append(history_entry)
            
            # Keep only last 50 entries - MAGIC NUMBER
            if len(self.history) > 50:
                self.history = self.history[-50:]
        
        # Update statistics
        if update_stats:
            if 'total_calculations' not in self.settings:
                self.settings['total_calculations'] = 0
            self.settings['total_calculations'] += 1
            
            # MAGIC NUMBERS for statistics
            if self.settings['total_calculations'] % 100 == 0:
                print("Milestone reached!")
        
        return result
    
    def convert_currency_with_multiple_checks(self, amount, from_currency, to_currency, user_preference=None, round_result=True):
        """
        Another LONG METHOD with DUPLICATED VALIDATION
        """
        # Validation (DUPLICATED from above)
        if abs(amount) > 1000000:  # MAGIC NUMBER
            return None
            
        # Check currencies exist
        valid_currencies = ['USD', 'EUR', 'GBP', 'JPY']
        if from_currency not in valid_currencies or to_currency not in valid_currencies:
            return None
        
        # Get conversion rate (hardcoded - should be config)
        rates = {
            'USD': {'EUR': 0.85, 'GBP': 0.73, 'JPY': 110.0},
            'EUR': {'USD': 1.18, 'GBP': 0.86, 'JPY': 129.5},
            'GBP': {'USD': 1.37, 'EUR': 1.16, 'JPY': 150.8},
            'JPY': {'USD': 0.0091, 'EUR': 0.0077, 'GBP': 0.0066}
        }
        
        converted = amount * rates[from_currency][to_currency]
        
        # Round based on currency - MAGIC NUMBERS
        if to_currency == 'JPY':
            converted = round(converted, 0)
        else:
            converted = round(converted, 2)
        
        # Save to history (DUPLICATED logic)
        history_entry = {
            'amount': amount,
            'from_currency': from_currency,
            'to_currency': to_currency,
            'result': converted,
            'type': 'conversion'
        }
        self.history.append(history_entry)
        
        return converted


class CalculatorReport:
    """
    FEATURE ENVY - Overly interested in Calculator's internal data
    """
    def __init__(self, calculator):
        self.calc = calculator
    
    def generate_usage_report(self):
        """FEATURE ENVY - Directly accesses calculator's history"""
        total_calcs = 0
        total_conversions = 0
        
        for entry in self.calc.history:  # Direct access
            if entry['type'] == 'calculation':
                total_calcs += 1
            elif entry['type'] == 'conversion':
                total_conversions += 1
        
        return f"Calculations: {total_calcs}, Conversions: {total_conversions}"
    
    def get_recent_activity(self):
        """FEATURE ENVY - Manipulates calculator's history directly"""
        recent = []
        for entry in self.calc.history[-10:]:  # Direct access
            recent.append(f"{entry['type']}: {entry.get('expression', entry.get('amount'))}")
        return recent


# Helper with DUPLICATED CODE
def validate_expression(expression):
    """DUPLICATED validation logic from Calculator class"""
    if len(expression) > 100:  # MAGIC NUMBER
        return False
        
    dangerous_chars = ['import', 'exec', 'eval', '__']
    for char in dangerous_chars:
        if char in expression:
            return False
    
    return True