import pickle
from collections import UserDict
from datetime import datetime, date, timedelta

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
	pass

class Phone(Field):
    def __init__(self, value):
        super().__init__(value)

        if len(value) != 10 or not value.isdigit():
            raise ValueError("Invalid phone number. Must contain exactly 10 digits.")


class Birthday(Field):
    def __init__(self, value):
        try:
            datetime.strptime(value, "%d.%m.%Y")
            super().__init__(value) 
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        
    def to_date(self):
        return datetime.strptime(self.value, "%d.%m.%Y").date()
        

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        phone = Phone(phone)
        self.phones.append(phone)

    def add_birthday(self, date):
        date = Birthday(date)
        self.birthday = date

    def remove_phone(self, phone):
        phone_obj = self.find_phone(phone) 
        if phone_obj:
            self.phones.remove(phone_obj)

    def edit_phone(self, old_phone, new_phone):
        old_phone_obj = self.find_phone(old_phone)
        if old_phone_obj:
            self.add_phone(new_phone)
            self.remove_phone(old_phone)
            return
        raise ValueError("File not found.")
    
                
    def find_phone(self, phone):
        for p in self.phones:
            if phone == p.value:
                return p

        return None

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}, birthday: {self.birthday}"


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)
        
    def delete(self, name):
        del self.data[name]
         
    def __str__(self):
        return str(self.values)
    
    def get_upcoming_birthdays(self, days=7):
        upcoming_birthdays = []
        today = date.today()

        for record in self.data.values():

            if record.birthday == None:
                continue

            birthday_this_year = record.birthday.to_date().replace(year=today.year)
            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)
            
            if 0 <= (birthday_this_year - today).days <= days:
                birthday_this_year = adjust_for_weekend(birthday_this_year)
                congratulation_date_str = date_to_string(birthday_this_year)
                upcoming_birthdays.append({
                    "name": record.name.value, 
                    "congratulation_date": congratulation_date_str})
        return upcoming_birthdays

def find_next_weekday(start_date, weekday):
    days_ahead = weekday - start_date.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return start_date + timedelta(days=days_ahead)

def date_to_string(date):
    return date.strftime("%Y.%m.%d")

def adjust_for_weekend(birthday):
    if birthday.weekday() >= 5:
        return find_next_weekday(birthday, 0)
    return birthday


def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Give me name and phone please."
        except KeyError:
            return "This user does not exist. Try another name."
        except IndexError:
            return "Give me a name too"
        except AttributeError:
            return "Contact not found."
    return inner


@input_error
def add_birthday(args, book):
    name, birthday, *_ = args
    record = book.find(name)
    if birthday:
        record.add_birthday(birthday)
        return "Birthday added."

@input_error
def show_birthday(args, book):
    username = args[0]
    record = book.find(username)
    return record.birthday

@input_error
def birthdays(book):
    result = 'All birthdays: \n'
    for d in book.get_upcoming_birthdays():
        for key, value in d.items():
            result += f"{key}: {value};\t"
        result += "\n"
    if result is None:
        return "No upcoming birthdays."
    return result


@input_error
def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


@input_error
def phone_username(args, book):
    username = args[0]
    record = book.find(username)
    return [phone.value for phone in record.phones]
    
    
    
@input_error
def show_all_contacts(book):
     result = 'All contacts: \n'
     for value in book.values():
        result += f"{value} \n"
     return result


@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    message = f"Username {name} is not in contacts."
    if record:
        record.edit_phone(old_phone, new_phone)
        message = "Username's phone changed."
    return message


@input_error
def main():
    book = load_data()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            save_data(book)
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(phone_username(args, book))
        elif command == "all":
            print(show_all_contacts(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(book))
        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()
