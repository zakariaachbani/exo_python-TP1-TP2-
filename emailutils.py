import re

def is_valid_email(email):
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email))

def extract_domain(email):
    return email.split("@")[1].lower()

def extract_username(email):
    return email.split("@")[0]

def find_emails_in_file(path):
    emails = []
    with open(path, "r") as f:
        for line in f:
            emails.extend(re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", line))
    return emails
