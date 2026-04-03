from Functions.get_files_info import get_files_info


def test(func):
    def wrapper(thing, another):
        if isinstance(func(thing, another), str):
            print(func(thing, another))
        if isinstance(func(thing, another), list):
            for stuff in func(thing, another):
                print(f"{stuff}")
    return wrapper

test_thing = test(get_files_info)

test_thing("./calculator", ".")

test_thing("./calculator", "pkg")

test_thing("./calculator", "/bin")

test_thing("./calculator", "../")