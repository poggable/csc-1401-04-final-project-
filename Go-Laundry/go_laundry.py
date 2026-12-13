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

ROW_LETTERS = "ABCDEFGHIJ"
DAYS_IN_MONTH = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
F_ID, F_NAME, F_BUILDING, F_DATE, F_TIME_IN, F_KG = 0, 1, 2, 3, 4, 5
F_SERVICE, F_TOKENS, F_MACHINE, F_CODE, F_STATUS, F_TIME_OUT = 6, 7, 8, 9, 10, 11


# ---------------- Clock helpers (provided) ----------------
def current_date():
    return datetime.now().strftime("%d/%m/%Y")


def current_time():
    return datetime.now().strftime("%H:%M")


# ---------------- File management ----------------
def load_students(filename):
    """Read the registry file.
    Return a tuple of four parallel lists: (ids, names, buildings, balances)."""
    ids, names, buildings, balances = [], [], [], []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\r\n")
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
            file.write("|".join([ids[i], names[i], buildings[i], str(balances[i])]) + "\n")


def load_log(filename):
    """Read the laundry log file. Return a list of records (list of lists)."""
    log = []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\r\n")
            if line.strip() != "":
                record = line.split("|")
                record[F_KG] = float(record[F_KG])
                record[F_TOKENS] = int(record[F_TOKENS])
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


def machine_label(row, col):
    return ROW_LETTERS[row] + str(col + 1)

def parse_machine_code(text):
    code = text.strip().upper()
    row, col = -1, -1
    if len(code) == 2 and code[1].isdigit():
        letter = ROW_LETTERS.find(code[0])
        number = int(code[1])
        if 0 <= letter < MACHINE_ROWS and 1 <= number <= MACHINE_COLS:
            row, col = letter, number - 1
    return (row, col)


def restore_machines(machines, log):
    """Mark as occupied ('X') every machine used by a record with status IN."""
    for record in log:
        if record[F_STATUS] == "IN":
            row, col = parse_machine_code(record[F_MACHINE])
            if row != -1:
                machines[row][col] = "X"


def count_free_machines(machines):
    free = 0
    for row in machines:
        for cell in row:
            if cell == ".":
                free += 1
    return free

def display_machines(machines):
    """Print the grid with row letters, column numbers and the free-machine count."""
    header = "  "
    for c in range(MACHINE_COLS):
        header += " " + str(c + 1)
    print(header)
    for r in range(len(machines)):
        line = ROW_LETTERS[r] + " "
        for c in range(len(machines[r])):
            line += " " + machines[r][c]
        print(line)
    print("Free machines:", count_free_machines(machines))


def choose_machine(machines):
    """Ask until a valid free machine code (e.g. B3) is entered.
    Return a tuple (row, col)."""
    row, col = -1, -1
    chosen = False
    while not chosen:
        row, col = parse_machine_code(input("Choose a machine: "))
        if row == -1:
            print(f"Enter a row letter A-{ROW_LETTERS[MACHINE_ROWS - 1]} and a column 1-{MACHINE_COLS}, e.g. B3.")
        elif machines[row][col] != ".":
            print("That machine is occupied.")
        else:
            chosen = True
    return (row, col)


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
    choice = 0
    while choice == 0:
        text = input("Choice: ").strip()
        if len(text) == 1 and text.isdigit() and 1 <= int(text) <= 8:
            choice = int(text)
        else:
            print("Enter a number from 1 to 8.")
    return choice


# ---------------- Validation and input ----------------
def is_valid_id(text):
    """Return True if text is exactly six digits and does not start with 0."""
    return len(text) == 6 and text.isdigit() and text[0] != "0"


def is_valid_time(text):
    """Return True if text is a valid HH:MM time."""
    valid = False
    if len(text) == 5 and text[2] == ":" and text[0:2].isdigit() and text[3:5].isdigit():
        valid = int(text[0:2]) <= 23 and int(text[3:5]) <= 59
    return valid


def is_valid_date(text):
    valid = False
    if len(text) == 10 and text[2] == "/" and text[5] == "/":
        if text[0:2].isdigit() and text[3:5].isdigit() and text[6:10].isdigit():
            day, month, year = int(text[0:2]), int(text[3:5]), int(text[6:10])
            if 1 <= month <= 12 and 2000 <= year <= 2099:
                days = DAYS_IN_MONTH[month - 1]
                if month == 2 and ((year % 4 == 0 and year % 100 != 0) or year % 400 == 0):
                    days = 29
                valid = 1 <= day <= days
    return valid


def is_valid_weight_text(text):
    digits, dots, others = 0, 0, 0
    for ch in text:
        if ch.isdigit():
            digits += 1
        elif ch == ".":
            dots += 1
        else:
            others += 1
    return len(text) <= 12 and digits >= 1 and dots <= 1 and others == 0

def read_weight():
    """Ask until a valid weight from MIN_KG to MAX_KG is entered. Return a float."""
    weight = 0.0
    valid = False
    while not valid:
        text = input("Weight: ").strip()
        if not is_valid_weight_text(text):
            print("Enter a number such as 4.2.")
        else:
            weight = float(text)
            if weight < MIN_KG:
                print(f"The minimum weight is {MIN_KG} kg.")
            elif weight > MAX_KG:
                print(f"The maximum is {MAX_KG} kg. Split the laundry into smaller loads.")
            else:
                valid = True
    return weight


def normalize_spaces(text):
    return " ".join(text.split())

def is_valid_name(text):
    name = normalize_spaces(text)
    words = name.split()
    valid = len(words) >= 2 and len(name) <= 40
    for word in words:
        if word[0] == "-" or word[-1] == "-" or "--" in word:
            valid = False
        for ch in word:
            if not (ch.isalpha() or ch == "-"):
                valid = False
    return valid

def read_name():
    name = ""
    while name == "":
        text = input("Full name: ")
        if is_valid_name(text):
            name = normalize_spaces(text).title()
        else:
            print("Enter at least two words, letters and hyphens only, max 40 characters.")
    return name


def read_id():
    student_id = ""
    while student_id == "":
        text = input("Student ID: ").strip()
        if is_valid_id(text):
            student_id = text
        else:
            print("An ID is 6 digits and cannot start with 0.")
    return student_id

def read_time(prompt):
    time_text = ""
    while time_text == "":
        text = input(prompt).strip()
        if is_valid_time(text):
            time_text = text
        else:
            print("Use the format HH:MM, for example 14:30.")
    return time_text

def read_date(prompt):
    date_text = ""
    while date_text == "":
        text = input(prompt).strip()
        if is_valid_date(text):
            date_text = text
        else:
            print("Use the format DD/MM/YYYY with a real date (years 2000-2099).")
    return date_text


def read_letter(prompt, allowed, error):
    answer = ""
    while answer == "":
        text = input(prompt).strip().upper()
        if len(text) == 1 and text in allowed:
            answer = text
        else:
            print(error)
    return answer

def read_yes_no(prompt):
    return read_letter(prompt, "YN", "Please answer Y or N.") == "Y"


def read_int_in_range(prompt, low, high):
    value = 0
    valid = False
    while not valid:
        text = input(prompt).strip()
        if text.isdigit() and len(text) <= 12:
            value = int(text)
            valid = low <= value <= high
        if not valid:
            print(f"Enter a whole number from {low} to {high}.")
    return value

def read_building():
    for i in range(len(BUILDINGS)):
        print(f"  {i + 1}. {BUILDINGS[i]}")
    return BUILDINGS[read_int_in_range("Building number: ", 1, len(BUILDINGS)) - 1]


def read_session_time(test_mode, prompt):
    if test_mode:
        time_text = read_time(prompt)
    else:
        time_text = current_time()
        print("Current time:", time_text)
    return time_text

def to_minutes(time_text):
    return int(time_text[0:2]) * 60 + int(time_text[3:5])


# ---------------- Search ----------------
def find_student(ids, student_id):
    """Return the index of student_id in ids, or -1 if not found."""
    index = -1
    i = 0
    while index == -1 and i < len(ids):
        if ids[i] == student_id:
            index = i
        i += 1
    return index


def find_active_load(log, student_id):
    """Return the index of the student's record with status IN, or -1."""
    index = -1
    i = 0
    while index == -1 and i < len(log):
        if log[i][F_ID] == student_id and log[i][F_STATUS] == "IN":
            index = i
        i += 1
    return index


def index_of_max(counts):
    best = 0
    for i in range(1, len(counts)):
        if counts[i] > counts[best]:
            best = i
    return best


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
    initials = (words[0][0] + words[-1][0]).upper()
    return initials + "-" + student_id[-3:] + "-" + date[0:2] + date[3:5] + "-" + time[0:2] + time[3:5]


# ---------------- Menu features ----------------
def get_or_register(ids, names, buildings, balances, student_id):
    index = find_student(ids, student_id)
    if index == -1:
        print("This ID is not registered.")
        if read_yes_no("Register this student now? (Y/N): "):
            name = read_name()
            building = read_building()
            ids.append(student_id)
            names.append(name)
            buildings.append(building)
            balances.append(0)
            index = len(ids) - 1
            print(f"Registered {name} ({building}) with 0 tokens.")
    return index


def confirm_name(stored_name):
    target = normalize_spaces(stored_name).lower()
    attempts = 0
    confirmed = False
    while not confirmed and attempts < MAX_ATTEMPTS:
        if normalize_spaces(input("Confirm by typing your full name: ")).lower() == target:
            confirmed = True
            print("Confirmation accepted.")
        else:
            attempts += 1
            print("Name does not match. Attempts left:", MAX_ATTEMPTS - attempts)
    return confirmed


def print_receipt(record, remaining_balance):
    print("---------- RECEIPT ----------")
    print("Name:", record[F_NAME])
    print("ID:", record[F_ID])
    print("Building:", record[F_BUILDING])
    print("Date/time:", record[F_DATE], record[F_TIME_IN])
    print(f"Weight: {record[F_KG]} kg   Service: {record[F_SERVICE]}")
    print(f"Tokens used: {record[F_TOKENS]}   Remaining: {remaining_balance}")
    print("Machine:", record[F_MACHINE])
    print("Confirmation code:", record[F_CODE])
    print("-----------------------------")


def check_in(ids, names, buildings, balances, log, machines, today, test_mode):
    """Menu option 1: new drop-off."""
    student_id = read_id()
    index = get_or_register(ids, names, buildings, balances, student_id)
    if index == -1:
        print("Drop-off cancelled.")
        return
    print(f"Welcome, {names[index]} ({buildings[index]}). Balance: {balances[index]} tokens.")
    if find_active_load(log, student_id) != -1:
        print("Refused: this student must first collect their current load.")
        return
    time_in = read_session_time(test_mode, "Time (HH:MM): ")
    if not (OPEN_HOUR <= int(time_in[0:2]) < CLOSE_HOUR):
        print(f"Refused: drop-offs are accepted from {OPEN_HOUR:02d}:00 to {CLOSE_HOUR:02d}:00.")
        return
    kg = read_weight()
    service = read_letter("Service (W/D/B): ", "WDB", "Enter W (wash), D (dry) or B (both).")
    tokens = calculate_tokens(kg, service)
    print("Cost:", tokens, "tokens")
    if balances[index] < tokens:
        print("Refused: not enough tokens. Short by", tokens - balances[index])
        return
    if count_free_machines(machines) == 0:
        print("Refused: no machine is free right now.")
        return
    display_machines(machines)
    row, col = choose_machine(machines)
    if not confirm_name(names[index]):
        print("Drop-off cancelled: name not confirmed.")
        return
    code = make_confirmation_code(names[index], student_id, today, time_in)
    record = [student_id, names[index], buildings[index], today, time_in, kg,
              service, tokens, machine_label(row, col), code, "IN", ""]
    balances[index] -= tokens
    machines[row][col] = "X"
    log.append(record)
    print_receipt(record, balances[index])


def read_pickup_time(record, today, test_mode):
    same_day = record[F_DATE] == today
    valid = False
    time_out = ""
    if test_mode:
        while not valid:
            time_out = read_time("Pick-up time (HH:MM): ")
            if same_day and to_minutes(time_out) < to_minutes(record[F_TIME_IN]):
                print("Pick-up cannot be earlier than drop-off (" + record[F_TIME_IN] + ").")
            else:
                valid = True
    else:
        time_out = current_time()
        print("Current time:", time_out)
        valid = not (same_day and to_minutes(time_out) < to_minutes(record[F_TIME_IN]))
    if not valid:
        time_out = ""
    return time_out

def check_out(log, machines, today, test_mode):
    """Menu option 2: pick up laundry."""
    student_id = read_id()
    position = find_active_load(log, student_id)
    if position == -1:
        print("No active load found for this ID.")
        return
    record = log[position]
    print(f"Active load: {record[F_NAME]}, machine {record[F_MACHINE]}, dropped off {record[F_DATE]} at {record[F_TIME_IN]}.")
    if not confirm_name(record[F_NAME]):
        print("Pick-up cancelled: name not confirmed.")
        return
    time_out = read_pickup_time(record, today, test_mode)
    if time_out == "":
        print("Pick-up cancelled: the time is earlier than the drop-off time.")
        return
    record[F_STATUS] = "COLLECTED"
    record[F_TIME_OUT] = today + " " + time_out
    row, col = parse_machine_code(record[F_MACHINE])
    machines[row][col] = "."
    print(f"Laundry collected at {record[F_TIME_OUT]}. Machine {record[F_MACHINE]} is now free.")


def print_table_header():
    print(f"{'ID':<8}{'Name':<25}{'Building':<12}{'Date':<12}{'In':<7}{'Kg':>5} {'Svc':<4}{'Tok':>3}  {'Mach':<5}{'Code':<18}{'Status':<11}Out")
    print("-" * 125)

def print_record_row(r):
    print(f"{r[F_ID]:<8}{r[F_NAME][:24]:<25}{r[F_BUILDING]:<12}{r[F_DATE]:<12}{r[F_TIME_IN]:<7}{r[F_KG]:>5} "
          f"{r[F_SERVICE]:<4}{r[F_TOKENS]:>3}  {r[F_MACHINE]:<5}{r[F_CODE]:<18}{r[F_STATUS]:<11}{r[F_TIME_OUT]}")


def display_log(log, today):
    """Menu option 3: show records whose drop-off date is today."""
    count = 0
    for record in log:
        if record[F_DATE] == today:
            if count == 0:
                print("Log for " + today + ":")
                print_table_header()
            print_record_row(record)
            count += 1
    if count == 0:
        print("No drop-offs recorded for " + today + ".")
    else:
        print(count, "load(s) today.")


def search_records(log):
    """Menu option 4: search all records by ID, partial name or building."""
    print("Search by: 1. Student ID   2. Name (partial)   3. Building")
    mode = read_int_in_range("Search option: ", 1, 3)
    if mode == 1:
        value = read_id()
    elif mode == 2:
        value = ""
        while value == "":
            value = normalize_spaces(input("Part of the name: ")).lower()
    else:
        value = read_building()
    matches = 0
    for record in log:
        if (mode == 1 and record[F_ID] == value) or (mode == 2 and value in record[F_NAME].lower()) \
                or (mode == 3 and record[F_BUILDING] == value):
            if matches == 0:
                print_table_header()
            print_record_row(record)
            matches += 1
    print(matches, "matching record(s).")


def recharge_tokens(ids, names, buildings, balances):
    """Menu option 6: add 1 to 20 tokens to a student's balance."""
    student_id = read_id()
    index = get_or_register(ids, names, buildings, balances, student_id)
    if index == -1:
        print("Recharge cancelled.")
    else:
        print(f"{names[index]}: current balance {balances[index]} tokens.")
        amount = read_int_in_range("Tokens to add (1-20): ", 1, 20)
        balances[index] += amount
        print(f"Added {amount} tokens. New balance: {balances[index]} tokens.")
        print(f"Amount due: {amount * TOKEN_PRICE} ({TOKEN_PRICE} per token)")


def count_uncollected(log):
    count = 0
    for record in log:
        if record[F_STATUS] == "IN":
            count += 1
    return count

def show_uncollected(log):
    print("Uncollected loads (all dates):", count_uncollected(log))
    for r in log:
        if r[F_STATUS] == "IN":
            print(f"  {r[F_ID]}  {r[F_NAME]:<25} machine {r[F_MACHINE]}  since {r[F_DATE]} {r[F_TIME_IN]}")


def show_extra_statistics(log, today):
    hour_counts = []
    for h in range(24):
        hour_counts.append(0)
    heaviest = -1
    for i in range(len(log)):
        if log[i][F_DATE] == today:
            hour_counts[int(log[i][F_TIME_IN][0:2])] += 1
            if heaviest == -1 or log[i][F_KG] > log[heaviest][F_KG]:
                heaviest = i
    hour = index_of_max(hour_counts)
    print(f"Busiest hour: {hour:02d}:00-{hour:02d}:59 ({hour_counts[hour]} load(s))")
    print(f"Heaviest load: {log[heaviest][F_KG]} kg ({log[heaviest][F_NAME]}, machine {log[heaviest][F_MACHINE]})")


def show_statistics(log, today):
    """Menu option 7: print today's statistics and all uncollected loads."""
    print("========== Statistics for " + today + " ==========")
    loads, total_kg, tokens_used = 0, 0.0, 0
    counts = []
    for b in BUILDINGS:
        counts.append(0)
    for record in log:
        if record[F_DATE] == today:
            loads += 1
            total_kg += record[F_KG]
            tokens_used += record[F_TOKENS]
            for b in range(len(BUILDINGS)):
                if BUILDINGS[b] == record[F_BUILDING]:
                    counts[b] += 1
    if loads == 0:
        print("No drop-offs today.")
    else:
        print("Loads:", loads)
        print(f"Total weight: {total_kg:.1f} kg   Average: {total_kg / loads:.2f} kg")
        print("Tokens used:", tokens_used)
        print("Loads per building:")
        for b in range(len(BUILDINGS)):
            print(f"  {BUILDINGS[b]:<12}{counts[b]}")
        busiest = index_of_max(counts)
        print(f"Busiest building: {BUILDINGS[busiest]} ({counts[busiest]} load(s))")
        show_extra_statistics(log, today)
    show_uncollected(log)


def close_day(ids, names, buildings, balances, log, today):
    pending = count_uncollected(log)
    if pending > 0:
        print(f"Warning: {pending} load(s) are still uncollected. They will stay saved.")
    closed = read_yes_no("Close the day and exit? (Y/N): ")
    if closed:
        save_students(STUDENTS_FILE, ids, names, buildings, balances)
        save_log(LOG_FILE, log)
        print("Data saved.")
        show_statistics(log, today)
        print("Goodbye!")
    return closed


# ---------------- Main ----------------
def main():
    """Load data, choose the clock mode, run the menu loop, save on closure."""
    ids, names, buildings, balances = load_students(STUDENTS_FILE)
    log = load_log(LOG_FILE)
    machines = create_machines(MACHINE_ROWS, MACHINE_COLS)
    restore_machines(machines, log)
    print("*** GoLaundry ***")
    test_mode = read_letter("Clock mode (L/T): ", "LT", "Enter L for live mode or T for test mode.") == "T"
    if test_mode:
        today = read_date("Working date: ")
    else:
        today = current_date()
        print("Working date:", today)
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
        else:
            running = not close_day(ids, names, buildings, balances, log, today)


main()
