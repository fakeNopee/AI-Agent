from Functions.get_file_content import get_file_content


test = f"{get_file_content("calculator", "main.py")}\n"
test = test + f"{get_file_content("calculator", "pkg/calculator.py")}\n"
test = test + f"{get_file_content("calculator", "/bin/cat")}\n"
test = test + f"{get_file_content("calculator", "lorem.txt")}\n"

print(test)