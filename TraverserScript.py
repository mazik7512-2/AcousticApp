from os import PathLike
import os


class TraverseContext:

    def __init__(self, path: [PathLike, str], mask: str, exclude_dirs=None, exclude_files=None, save_file: str = "traverse.txt"):
        if exclude_files is None:
            exclude_files = []
        if exclude_dirs is None:
            exclude_dirs = []
        self._path = path
        self._mask = mask
        self._save_file = save_file
        self._exclude_dirs = exclude_dirs
        self._exclude_files = exclude_files

    def traverse_folder(self, path: [PathLike, str] = None, mask: str = None):
        _path = self._path if not path else path
        _mask = self._mask if not mask else mask
        file_desc = open(self._save_file, "a", encoding='utf-8')
        for f in os.listdir(_path):
            abs_path = _path + "\\" + f
            if os.path.isdir(abs_path) and f not in self._exclude_dirs:
                self.traverse_folder(abs_path, _mask)
            else:
                self.process_file(file_desc, abs_path)
        file_desc.close()

    def process_file(self, file_desc, filename: str):
        _filename = os.path.basename(filename)
        rel_path = os.path.relpath(filename, self._path)
        if filename.endswith(self._mask) and _filename not in self._exclude_files:
            try:
                with open(filename, "r") as mask_file:
                    data = mask_file.read()
                    file_desc.write(r"Файл " + rel_path + ": \n\r" + data + "\n\r\n\r")
            except UnicodeDecodeError as e:
                print("exception=", rel_path)
                print(e.reason)
                print(e.start)
                print(e.object)


if __name__ == "__main__":
    c = TraverseContext(os.getcwd(), ".py", ["venv"], ["rc_images.py", "SoundPressureProblem.py"])
    c.traverse_folder()
