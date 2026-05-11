# Sign Up / Log In System

#### Portfolio project

A Flask-based sign up and log in system with database integration and basic security features.

---

# How to use

## Windows

1. Make sure Python is installed
2. Open `Scripts/.env`
3. Replace:

```env
set_your_key
```

with your actual secret key.

4. Double click `run.bat`
5. Wait until the virtual environment is created and all dependencies are installed

## Linux / macOS

1. Make sure Python is installed
2. Open `Scripts/.env`
3. Replace:

```env
set_your_key
```

with your actual secret key.

4. Open a terminal in the Flask project folder
5. Make the script executable:

```bash
chmod +x run.sh
```

6. Run the script:

```bash
./run.sh
```

7. Wait until the virtual environment is created and all dependencies are installed

---

# Security Features

The project includes:

* Duplicate username protection
* CSRF protection
* Secure session cookies
* Password requirements validation
* Rate limiting
* Login attempt lockout
* Argon2 password hashing
* SQL injection protection
* XSS protection"# flask-system" 
