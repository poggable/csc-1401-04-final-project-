# ============================================================
# CSC 1401 - Final Course Project: GoLaundry
# Team members and IDs: Mohamed Tilioua <196091>
# Section: 04
#
# Rename this file to go_laundry.py and write the body of every
# function. Do not change the required function names or parameters.
# You may add your own helper functions.
# ============================================================

from datetime import datetime

# ---------------- Constants (do not change) ----------------
BUILDINGS = ("Building 1", "Building 2", "Building 3", "Building 4",
             "Building 5", "Building 6", "Building 7", "Building 8")
WEIGHT_LIMITS = (3.0, 6.0, 9.0)
MIN_KG = 0.5
MAX_KG = 9.0
OPEN_HOUR = 8
CLOSE_HOUR = 22
TOKEN_PRICE = 10
MACHINE_ROWS = 3
MACHINE_COLS = 4
MAX_ATTEMPTS = 3
STUDENTS_FILE = "students.txt"
LOG_FILE = "laundry_log.txt"


# ---------------- Clock helpers (provided) ----------------
def current_date():
    return datetime.now().strftime("%d/%m/%Y")


def current_time():
    return datetime.now().strftime("%H:%M")


# ---------------- File management ----------------
def load_students(filename):
    """Read the registry file.
    Return a tuple of four parallel lists: (ids, names, buildings, balances)."""
    ids = []
    names = []
    buildings = []
    balances = []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\n")
            if line.strip() != "":
                fields = line.split("|")
                ids.append(fields[0])
                names.append(fields[1])
                buildings.append(fields[2])
                balances.append(int(fields[3]))
    return (ids, names, buildings, balances)

def save_students(filename, ids, names, buildings, balances):
    """Rewrite the registry file, one student per line, fields separated by |."""
    with open(filename, "w", encoding="utf-8") as file:
        for i in range(len(ids)):
            file.write(ids[i] + "|" + names[i] + "|" + buildings[i] + "|" + str(balances[i]) + "\n")

def load_log(filename):
    """Read the laundry log file. Return a list of records (list of lists)."""
    log = []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\n")
            if line.strip() != "":
                record = line.split("|")
                record[5] = float(record[5])
                record[7] = int(record[7])
                log.append(record)
    return log

def save_log(filename, log):
    """Rewrite the laundry log file, one record per line, fields separated by |."""
    with open(filename, "w", encoding="utf-8") as file:
        for record in log:
            fields = []
            for value in record:
                fields.append(str(value))
            file.write("|".join(fields) + "\n")


# ---------------- Machines ----------------
def create_machines(rows, cols):
    """Return a 2D list of rows x cols free machines ('.')."""
    machines = []
    for r in range(rows):
        row = []
        for c in range(cols):
            row.append(".")
        machines.append(row)
    return machines

def machine_position(code):
    code = code.strip().upper()
    if len(code) == 2 and code[0] in "ABC" and code[1] in "1234":
        return ("ABC".find(code[0]), int(code[1]) - 1)
    return (-1, -1)

def restore_machines(machines, log):
    """Mark as occupied ('X') every machine used by a record with status IN."""
    for record in log:
        if record[10] == "IN":
            pos = machine_position(record[8])
            machines[pos[0]][pos[1]] = "X"

def count_free(machines):
    free = 0
    for row in machines:
        for cell in row:
            if cell == ".":
                free = free + 1
    return free

def display_machines(machines):
    """Print the grid with row letters, column numbers and the free-machine count."""
    print("   1 2 3 4")
    for r in range(len(machines)):
        print("ABC"[r] + "  " + " ".join(machines[r]))
    print("Free machines:", count_free(machines))

def choose_machine(machines):
    """Ask until a valid free machine code (e.g. B3) is entered.
    Return a tuple (row, col)."""
    pos = (-1, -1)
    while pos[0] == -1:
        pos = machine_position(input("Choose a machine: "))
        if pos[0] == -1:
            print("Enter a row A-C and a column 1-4, for example B3.")
        elif machines[pos[0]][pos[1]] != ".":
            print("That machine is occupied.")
            pos = (-1, -1)
    return pos


# ---------------- Menu ----------------
def display_menu():
    """Print the main menu."""
    print("\n========= GoLaundry =========")
    print("1. New drop-off (check-in)")
    print("2. Pick up laundry (check-out)")
    print("3. View today's log")
    print("4. Search records")
    print("5. Machine status")
    print("6. Recharge tokens")
    print("7. Daily statistics")
    print("8. Close the day and exit")

def get_menu_choice():
    """Ask until a valid choice from 1 to 8 is entered. Return it as an int."""
    text = input("Choice: ").strip()
    while len(text) != 1 or text < "1" or text > "8":
        print("Enter a number from 1 to 8.")
        text = input("Choice: ").strip()
    return int(text)


# ---------------- Validation and input ----------------
def is_valid_id(text):
    """Return True if text is exactly six digits and does not start with 0."""
    return len(text) == 6 and text.isdigit() and text[0] != "0"

def is_valid_time(text):
    """Return True if text is a valid HH:MM time."""
    if len(text) != 5 or text[2] != ":" or not text[0:2].isdigit() or not text[3:5].isdigit():
        return False
    return int(text[0:2]) <= 23 and int(text[3:5]) <= 59

def read_weight():
    """Ask until a valid weight from MIN_KG to MAX_KG is entered. Return a float."""
    return read_data("Weight: ", "weight")

def check_data(text, kind):
    if kind == "ID":
        return is_valid_id(text)
    if kind == "time":
        return is_valid_time(text)
    if kind == "service":
        return text == "W" or text == "D" or text == "B"
    if kind == "answer":
        return text == "Y" or text == "N"
    if kind == "mode":
        return text == "L" or text == "T"
    if kind == "building" or kind == "tokens" or kind == "option":
        if not text.isdigit() or len(text) > 2:
            return False
        if kind == "building":
            return int(text) >= 1 and int(text) <= len(BUILDINGS)
        if kind == "tokens":
            return int(text) >= 1 and int(text) <= 20
        return int(text) >= 1 and int(text) <= 3
    if kind == "date":
        if len(text) != 10 or text[2] != "/" or text[5] != "/" or not (text[0:2] + text[3:5] + text[6:10]).isdigit():
            return False
        day = int(text[0:2])
        month = int(text[3:5])
        year = int(text[6:10])
        return day >= 1 and day <= 31 and month >= 1 and month <= 12 and year >= 2000 and year <= 2099
    if kind == "weight":
        if text == "." or len(text) > 12 or text.count(".") > 1 or not text.replace(".", "").isdigit():
            return False
        return float(text) >= MIN_KG and float(text) <= MAX_KG
    words = text.split()
    valid = len(words) >= 2 and len(" ".join(words)) <= 40
    for word in words:
        if word[0] == "-" or word[-1] == "-" or not word.replace("-", "").isalpha():
            valid = False
    return valid

def read_data(prompt, kind):
    if kind == "building":
        for i in range(len(BUILDINGS)):
            print(" ", i + 1, "-", BUILDINGS[i])
    text = input(prompt).strip()
    if kind == "service" or kind == "answer" or kind == "mode":
        text = text.upper()
    while not check_data(text, kind):
        print("Invalid " + kind + ", try again.")
        text = input(prompt).strip()
        if kind == "service" or kind == "answer" or kind == "mode":
            text = text.upper()
    if kind == "weight":
        return float(text)
    if kind == "building":
        return BUILDINGS[int(text) - 1]
    if kind == "tokens" or kind == "option":
        return int(text)
    if kind == "name":
        return " ".join(text.split()).title()
    return text

def get_time(test_mode, prompt):
    if test_mode:
        return read_data(prompt, "time")
    print("Current time:", current_time())
    return current_time()


# ---------------- Search ----------------
def find_student(ids, student_id):
    """Return the index of student_id in ids, or -1 if not found."""
    index = -1
    for i in range(len(ids)):
        if ids[i] == student_id:
            index = i
    return index

def find_active_load(log, student_id):
    """Return the index of the student's record with status IN, or -1."""
    index = -1
    for i in range(len(log)):
        if log[i][0] == student_id and log[i][10] == "IN":
            index = i
    return index


# ---------------- Calculations ----------------
def calculate_tokens(kg, service):
    """Return the token cost for a load of kg kilograms and service W, D or B."""
    if kg <= WEIGHT_LIMITS[0]:
        tokens = 1
    elif kg <= WEIGHT_LIMITS[1]:
        tokens = 2
    else:
        tokens = 3
    if service == "B":
        tokens = tokens * 2
    return tokens

def make_confirmation_code(name, student_id, date, time):
    """Return a code such as SI-417-0712-1430."""
    words = name.split()
    initials = words[0][0].upper() + words[-1][0].upper()
    return initials + "-" + student_id[3:6] + "-" + date[0:2] + date[3:5] + "-" + time[0:2] + time[3:5]


# ---------------- Menu features ----------------
def get_student(ids, names, buildings, balances, student_id):
    index = find_student(ids, student_id)
    if index == -1:
        print("This ID is not registered.")
        if read_data("Register this student? (Y/N): ", "answer") == "Y":
            ids.append(student_id)
            names.append(read_data("Full name: ", "name"))
            buildings.append(read_data("Building number: ", "building"))
            balances.append(0)
            index = len(ids) - 1
            print("Registered", names[index], "with 0 tokens.")
    return index

def confirm_name(stored_name):
    attempts = 0
    confirmed = False
    while not confirmed and attempts < MAX_ATTEMPTS:
        typed = input("Confirm by typing your full name: ")
        if " ".join(typed.split()).lower() == " ".join(stored_name.split()).lower():
            print("Confirmation accepted.")
            confirmed = True
        else:
            attempts = attempts + 1
            print("Name does not match.", MAX_ATTEMPTS - attempts, "attempt(s) left.")
    return confirmed

def print_receipt(record, remaining_balance):
    print("---------- RECEIPT ----------")
    print("Name:", record[1])
    print("ID:", record[0])
    print("Building:", record[2])
    print("Date/time:", record[3], record[4])
    print("Weight:", record[5], "kg   Service:", record[6])
    print("Tokens used:", record[7], "  Remaining:", remaining_balance)
    print("Machine:", record[8])
    print("Confirmation code:", record[9])
    print("-----------------------------")

def check_in(ids, names, buildings, balances, log, machines, today, test_mode):
    """Menu option 1: new drop-off."""
    student_id = read_data("Student ID: ", "ID")
    i = get_student(ids, names, buildings, balances, student_id)
    if i == -1:
        return
    print("Welcome,", names[i], "(" + buildings[i] + "). Balance:", balances[i], "tokens.")
    if find_active_load(log, student_id) != -1:
        print("Refused: you must collect your current load first.")
        return
    time_in = get_time(test_mode, "Time (HH:MM): ")
    if int(time_in[0:2]) < OPEN_HOUR or int(time_in[0:2]) >= CLOSE_HOUR:
        print("Refused: drop-offs are accepted from 08:00 to 22:00 only.")
        return
    kg = read_weight()
    service = read_data("Service (W/D/B): ", "service")
    tokens = calculate_tokens(kg, service)
    print("Cost:", tokens, "tokens")
    if balances[i] < tokens:
        print("Refused: not enough tokens. You are short by", tokens - balances[i])
        return
    if count_free(machines) == 0:
        print("Refused: no machine is free.")
        return
    display_machines(machines)
    pos = choose_machine(machines)
    if not confirm_name(names[i]):
        print("Drop-off cancelled.")
        return
    machine = "ABC"[pos[0]] + str(pos[1] + 1)
    code = make_confirmation_code(names[i], student_id, today, time_in)
    record = [student_id, names[i], buildings[i], today, time_in, kg, service, tokens, machine, code, "IN", ""]
    balances[i] = balances[i] - tokens
    machines[pos[0]][pos[1]] = "X"
    log.append(record)
    print_receipt(record, balances[i])

def check_out(log, machines, today, test_mode):
    """Menu option 2: pick up laundry."""
    i = find_active_load(log, read_data("Student ID: ", "ID"))
    if i == -1:
        print("No active load found for this ID.")
        return
    record = log[i]
    print("Load in machine", record[8], "since", record[3], record[4])
    if not confirm_name(record[1]):
        print("Pick-up cancelled.")
        return
    drop_minutes = int(record[4][0:2]) * 60 + int(record[4][3:5])
    time_out = get_time(test_mode, "Pick-up time (HH:MM): ")
    too_early = record[3] == today and int(time_out[0:2]) * 60 + int(time_out[3:5]) < drop_minutes
    if too_early and not test_mode:
        print("Pick-up cannot be before the drop-off time.")
        return
    while too_early:
        print("Pick-up cannot be before the drop-off time", record[4])
        time_out = get_time(test_mode, "Pick-up time (HH:MM): ")
        too_early = record[3] == today and int(time_out[0:2]) * 60 + int(time_out[3:5]) < drop_minutes
    record[10] = "COLLECTED"
    record[11] = today + " " + time_out
    pos = machine_position(record[8])
    machines[pos[0]][pos[1]] = "."
    print("Laundry collected. Machine", record[8], "is now free.")

def print_rows(records):
    print("ID".ljust(8) + "Name".ljust(24) + "Building".ljust(12) + "Date".ljust(12) + "In".ljust(7)
          + "Kg".ljust(6) + "Sv".ljust(4) + "Tk".ljust(4) + "M".ljust(5) + "Code".ljust(18) + "Status".ljust(11) + "Out")
    for r in records:
        print(r[0].ljust(8) + r[1][0:23].ljust(24) + r[2].ljust(12) + r[3].ljust(12) + r[4].ljust(7)
              + str(r[5]).ljust(6) + r[6].ljust(4) + str(r[7]).ljust(4) + r[8].ljust(5) + r[9].ljust(18)
              + r[10].ljust(11) + r[11])

def display_log(log, today):
    """Menu option 3: show records whose drop-off date is today."""
    todays = []
    for record in log:
        if record[3] == today:
            todays.append(record)
    if len(todays) == 0:
        print("No drop-offs today.")
    else:
        print_rows(todays)

def search_records(log):
    """Menu option 4: search all records by ID, partial name or building."""
    option = read_data("Search by 1) ID  2) Name  3) Building: ", "option")
    if option == 1:
        value = read_data("Student ID: ", "ID")
    elif option == 2:
        value = " ".join(input("Part of the name: ").split()).lower()
    else:
        value = read_data("Building number: ", "building")
    matches = []
    for record in log:
        if (option == 1 and record[0] == value) or (option == 2 and value in record[1].lower()) or (option == 3 and record[2] == value):
            matches.append(record)
    if len(matches) > 0:
        print_rows(matches)
    print(len(matches), "record(s) found.")

def recharge_tokens(ids, names, buildings, balances):
    """Menu option 6: add 1 to 20 tokens to a student's balance."""
    i = get_student(ids, names, buildings, balances, read_data("Student ID: ", "ID"))
    if i == -1:
        return
    print(names[i], "has", balances[i], "tokens.")
    amount = read_data("Tokens to add (1-20): ", "tokens")
    balances[i] = balances[i] + amount
    print("New balance:", balances[i], "- Amount due:", amount * TOKEN_PRICE)

def count_uncollected(log):
    count = 0
    for record in log:
        if record[10] == "IN":
            count = count + 1
    return count

def show_statistics(log, today):
    """Menu option 7: print today's statistics and all uncollected loads."""
    loads = 0
    total_kg = 0.0
    tokens = 0
    counts = [0, 0, 0, 0, 0, 0, 0, 0]
    for record in log:
        if record[3] == today:
            loads = loads + 1
            total_kg = total_kg + record[5]
            tokens = tokens + record[7]
            for b in range(len(BUILDINGS)):
                if BUILDINGS[b] == record[2]:
                    counts[b] = counts[b] + 1
    print("===== Statistics for", today, "=====")
    if loads == 0:
        print("No drop-offs today.")
    else:
        print("Loads:", loads, "| Total:", round(total_kg, 1), "kg | Average:", round(total_kg / loads, 2), "kg | Tokens used:", tokens)
        busiest = 0
        for b in range(len(BUILDINGS)):
            print("  " + BUILDINGS[b] + ":", counts[b])
            if counts[b] > counts[busiest]:
                busiest = b
        print("Busiest building:", BUILDINGS[busiest])
    print("Uncollected loads (all dates):", count_uncollected(log))
    for record in log:
        if record[10] == "IN":
            print("  " + record[0], record[1], "- machine", record[8], "- since", record[3])


# ---------------- Main ----------------
def main():
    """Load data, choose the clock mode, run the menu loop, save on closure."""
    students = load_students(STUDENTS_FILE)
    ids = students[0]
    names = students[1]
    buildings = students[2]
    balances = students[3]
    log = load_log(LOG_FILE)
    machines = create_machines(MACHINE_ROWS, MACHINE_COLS)
    restore_machines(machines, log)
    print("*** GoLaundry ***")
    test_mode = read_data("Clock mode (L/T): ", "mode") == "T"
    if test_mode:
        today = read_data("Working date: ", "date")
    else:
        today = current_date()
    running = True
    while running:
        display_menu()
        choice = get_menu_choice()
        if choice == 1:
            check_in(ids, names, buildings, balances, log, machines, today, test_mode)
        elif choice == 2:
            check_out(log, machines, today, test_mode)
        elif choice == 3:
            display_log(log, today)
        elif choice == 4:
            search_records(log)
        elif choice == 5:
            display_machines(machines)
        elif choice == 6:
            recharge_tokens(ids, names, buildings, balances)
        elif choice == 7:
            show_statistics(log, today)
        elif choice == 8:
            if count_uncollected(log) > 0:
                print("Warning:", count_uncollected(log), "load(s) not collected yet. They stay saved.")
            if read_data("Close the day and exit? (Y/N): ", "answer") == "Y":
                save_students(STUDENTS_FILE, ids, names, buildings, balances)
                save_log(LOG_FILE, log)
                show_statistics(log, today)
                running = False


main()
