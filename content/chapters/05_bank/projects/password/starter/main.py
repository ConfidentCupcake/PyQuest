# Password generator
import secrets
import string

letters = int(input("Letters? "))

password = ""
for _ in range(letters):
    password += secrets.choice(string.ascii_letters)

print(password)
