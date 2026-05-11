import string

class Validate:
    def __init__(self, string):
        self.string = string

    def username_is_valid(self):
        if not self.string:
            return False

        if len(self.string) <= 3 or len(self.string) >= 20:
            return False
        
        if ' ' in self.string:
            return False
        
        if not self.string.isprintable():
            return False
        
        return True

    def is_valid(self):
        return self.username_is_valid()
    
    def pswd_requirements(self):
        if not self.string:
            return False

        if len(self.string) < 8 or len(self.string) > 128:
            return False
        
        if not any(char.isupper() for char in self.string):
            return False
        
        if not any(char.islower() for char in self.string):
            return False
        
        if not any(char.isdigit() for char in self.string):
            return False
        
        if not any(char in string.punctuation for char in self.string):
            return False
        
        return True