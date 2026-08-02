from pathlib import Path
import os

def create():
    try:
        name = input("Enter the name: ")
        path = Path(name)
        if not path.exists():
            with open(path, 'w') as fs:
                data = input("Enter the data: ")
                fs.write(data)
            print("File created successfully")
        else:
            print("File already exists")
    except Exception as err:
        print(f"an error occurred as {err}")
def read():
    try:
        name = input("Enter the name: ")
        path = Path(name)
        if path.exists():
            with open(path, 'r') as fs:
                data = fs.read()
                print(data)
        else:
            print("File does not exist")
    except Exception as err:
        print(f"an error occurred as {err}")
def update():
    try:
        name = input("enter the name: ")
        path = Path(name)

        if path.exists():
            print("1 to rename")
            print("2 to append")
            print("3 to overwrite")
            num = int(input("Enter your choice: "))
            if num == 1:
                new_name = input("Enter the new name: ")
                if not Path(new_name).exists():
                    path.rename(Path(new_name))
                    print("File renamed successfully") 
                else:
                    print("File already exists") 
            elif num == 2:
                with open(path, 'a') as fs:
                    data = input("enter data: ")
                    fs.write(data)
                print("Data appended successfully")
            elif num == 3:
                with open(path, 'w') as fs:
                    data = input("enter data: ")
                    fs.write(data)
                    print("successful")
            else:
                print("Invalid choice")
    except Exception as err:
        print(f"an error occurred as {err}")
                    
def delete():
    try:
        name = input("enter the name: ")
        path = Path(name)
        if path.exists():
            os.remove(path)
            print("File deleted successfully")
        else:
            print("File does not exist")
    except Exception as err:
        print(f"an error occurred as {err}")
    
print("1 to create")
print("2 to read")
print("3 to update")
print("4 to delete")

choice = int(input("Enter your choice: "))

if choice == 1:
    create()
elif choice == 2:
    read()
elif choice == 3:
    update()
elif choice == 4:
    delete()
else:
    print("Invalid choice")