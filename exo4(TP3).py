from collections import defaultdict
from emailutils import is_valid_email, extract_domain, find_emails_in_file

emails = find_emails_in_file("emails.txt")

valid_emails = [e for e in emails if is_valid_email(e)]

domains = defaultdict(list)
for email in valid_emails:
    domains[extract_domain(email)].append(email)

for domain, lst in domains.items():
    with open(f"{domain.split('.')[0]}.txt", "w") as f:
        f.write("\n".join(lst))
