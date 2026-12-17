"""Says what is wrong with a file name in one line, where Python would print twenty."""
import sys


def run(main, argv=None):
    try:
        return main(sys.argv[1:] if argv is None else argv)
    except FileNotFoundError as e:
        return f"{e.filename}: there is no file or folder of that name here"
    except IsADirectoryError as e:
        return f"{e.filename} is a folder, and a file was wanted"
    except NotADirectoryError as e:
        return f"{e.filename} is a file, and a folder was wanted"
    except PermissionError as e:
        return f"{e.filename}: not allowed to read or write that"
