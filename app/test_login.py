
from getpass import getpass

from app.auth import authenticate_customer


def main():
    email = input("Email: ")
    password = getpass("Password: ")

    customer = authenticate_customer(email, password)

    if customer:
        print("Login successful!")
        print("Welcome,", customer["full_name"])
        print("Customer ID:", customer["customer_id"])
    else:
        print("Invalid email or password.")


if __name__ == "__main__":
    main()
