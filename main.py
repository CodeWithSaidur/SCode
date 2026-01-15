import os
import subprocess
import tkinter as tk
import webbrowser
from tkinter import filedialog, scrolledtext
import pyautogui
from pygments import lex
from pygments.lexers import (
    CLexer,
    CSharpLexer,
    CppLexer,
    HtmlLexer,
    JavaLexer,
    JavascriptLexer,
    PhpLexer,
    PythonLexer,
)
from pygments.styles import get_style_by_name


class TextEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("SCode")

        self.process = None  # Track the running process

        # Create the navigation bar
        self.navbar = tk.Frame(root, bg="lightgray")
        self.navbar.pack(side="top", fill="x")

        # Create the main menu
        self.menu = tk.Menu(root)
        self.root.config(menu=self.menu)

        # File menu
        file_menu = tk.Menu(self.menu, tearoff=0)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_command(label="Save As...", command=self.save_file_as)
        file_menu.add_command(label="Exit", command=root.quit)
        self.menu.add_cascade(label="File", menu=file_menu)

        # Tools menu
        tools_menu = tk.Menu(self.menu, tearoff=0)
        tools_menu.add_command(label="Run", command=self.run_code, accelerator="Alt+R")
        tools_menu.add_command(
            label="Clear Terminal", command=self.clear_terminal, accelerator="Alt+D"
        )
        self.menu.add_cascade(label="Tools", menu=tools_menu)

        # Language menu
        self.language_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Language", menu=self.language_menu)

        # Add languages to the language menu
        languages = ["Python", "C", "C++", "C#", "Java", "HTML", "JavaScript", "PHP"]
        self.language_var = tk.StringVar(root, "Python")  # Default language
        for language in languages:
            self.language_menu.add_radiobutton(
                label=language,
                variable=self.language_var,
                value=language,
                command=self.update_language_label,
            )

        # Download menu
        download_menu = tk.Menu(self.menu, tearoff=0)
        download_menu.add_command(
            label="Python",
            command=lambda: self.download_file("https://www.python.org/downloads/"),
        )
        download_menu.add_command(
            label="C/C++",
            command=lambda: self.download_file(
                "https://sourceforge.net/projects/mingw/"
            ),
        )
        download_menu.add_command(
            label="C#",
            command=lambda: self.download_file(
                "https://dotnet.microsoft.com/en-us/download"
            ),
        )
        download_menu.add_command(
            label="Java",
            command=lambda: self.download_file(
                "https://www.oracle.com/in/java/technologies/downloads/"
            ),
        )
        download_menu.add_command(
            label="JavaScript",
            command=lambda: self.download_file(
                "https://nodejs.org/en/download/prebuilt-installer"
            ),
        )
        download_menu.add_command(
            label="PHP",
            command=lambda: self.download_file(
                "https://www.apachefriends.org/download.html"
            ),
        )
        self.menu.add_cascade(label="Download", menu=download_menu)

        # Developer menu
        developer_menu = tk.Menu(self.menu, tearoff=0)
        developer_menu.add_command(label="Saidur Rohman Barbhuiya")
        developer_menu.add_command(label="+91 9706216141")
        self.menu.add_cascade(label="Developer", menu=developer_menu)

        # Create the text area
        self.text_area = scrolledtext.ScrolledText(
            root, wrap="word", undo=True, font=("Monolisa", 14, "italic"), fg="black"
        )
        self.text_area.pack(fill="both", expand=True)

        # Set the tab width to 4 spaces
        self.text_area.config(tabs=("0.5c",))

        # Set window size to full screen
        screen_width = 1500
        screen_height = 800
        self.root.geometry(f"{screen_width}x{screen_height}")

        # Event bindings
        self.text_area.bind("<KeyRelease>", self.on_key_release)
        self.root.bind_all("<Alt-r>", lambda event: self.run_code())
        self.root.bind_all("<Alt-d>", lambda event: self.clear_terminal())
        self.text_area.bind("<Control-MouseWheel>", self.zoom_text)

        # Code templates
        self.code_templates = {
            "Python": 'print("Hello, World! From Python")\n',
            "C": '#include <stdio.h>\nint main() {\n    printf("Hello, World! From C\\n");\n    return 0;\n}\n',
            "C++": '#include <iostream>\nint main() {\n    std::cout << "Hello, World! From C++" << std::endl;\n    return 0;\n}\n',
            "Java": 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World! From Java");\n    }\n}\n',
            "JavaScript": 'console.log("Hello, World! From JavaScript");\n',
            "PHP": '<?php\n    echo "Hello, World! From PHP";\n?>\n',
            "HTML": "<!DOCTYPE html>\n<html>\n<head>\n    <title>Hello, World! From HTML</title>\n</head>\n<body>\n    <h1>Hello, World! From HTML</h1>\n</body>\n</html>\n",
            "C#": 'using System;\nclass Program {\n    static void Main() {\n        Console.WriteLine("Hello, World! From C#");\n    }\n}\n',
        }

        self.update_language_label()

    def open_file(self, event=None):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("C Files", "*.c"),
                ("C++ Files", "*.cpp"),
                ("C# Files", "*.cs"),
                ("Java Files", "*.java"),
                ("HTML Files", "*.html"),
                ("JavaScript Files", "*.js"),
                ("PHP Files", "*.php"),
            ]
        )
        if file_path:
            with open(file_path, "r") as file:
                content = file.read()
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, content)
                self.highlight_syntax()

    def save_file(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Python Files", "*.py"),
                ("C Files", "*.c"),
                ("C++ Files", "*.cpp"),
                ("C# Files", "*.cs"),
                ("Java Files", "*.java"),
                ("HTML Files", "*.html"),
                ("JavaScript Files", "*.js"),
                ("PHP Files", "*.php"),
            ],
        )
        if file_path:
            with open(file_path, "w") as file:
                content = self.text_area.get(1.0, tk.END)
                file.write(content)

    def save_file_as(self):
        self.save_file()

    def highlight_syntax(self):
        content = self.text_area.get(1.0, tk.END)
        lexer = self.get_lexer_by_language(self.language_var.get())
        tokens = lex(content, lexer)
        self.text_area.mark_set("range_start", "1.0")
        for ttype, value in tokens:
            self.text_area.mark_set("range_end", "range_start + %dc" % len(value))
            self.text_area.tag_add(str(ttype), "range_start", "range_end")
            self.text_area.mark_set("range_start", "range_end")
        self.apply_syntax_highlighting()

    @staticmethod
    def get_lexer_by_language(language):
        if language == "Python":
            return PythonLexer()
        if language == "C":
            return CLexer()
        if language == "C++":
            return CppLexer()
        if language == "Java":
            return JavaLexer()
        if language == "JavaScript":
            return JavascriptLexer()
        if language == "PHP":
            return PhpLexer()
        if language == "HTML":
            return HtmlLexer()
        if language == "C#":
            return CSharpLexer()

    def on_key_release(self, event=None):
        self.highlight_syntax()

    def run_code(self, event=None):
        code = self.text_area.get(1.0, tk.END)
        selected_language = self.language_var.get()

        try:
            if selected_language == "Python":
                self.execute_python_code(code)
            elif selected_language == "C":
                self.execute_c_code(code)
            elif selected_language == "C++":
                self.execute_cpp_code(code)
            elif selected_language == "Java":
                self.execute_java_code(code)
            elif selected_language == "JavaScript":
                self.execute_javascript_code(code)
            elif selected_language == "PHP":
                self.execute_php_code(code)
            elif selected_language == "HTML":
                self.execute_html_code(code)
            elif selected_language == "C#":
                self.execute_csharp_code(code)
        except FileNotFoundError:
            print(f"Error: {selected_language} not installed or not found in PATH.")

    def execute_python_code(self, code):
        # Save the code to a temporary file
        with open("temp.py", "w") as file:
            file.write(code)
        # Open a new terminal and run the Python script
        if os.name == "nt":  # Windows
            subprocess.Popen(["start", "cmd", "/k", "python temp.py"], shell=True)
        else:  # macOS/Linux
            subprocess.Popen(["gnome-terminal", "--", "python3", "temp.py"])

    def execute_c_code(self, code):
        # Save the code to a temporary file
        with open("temp.c", "w") as file:
            file.write(code)
        # Compile and run the C code in a new terminal
        if os.name == "nt":  # Windows
            subprocess.Popen(
                ["start", "cmd", "/k", "gcc temp.c -o temp && temp"], shell=True
            )
        else:  # macOS/Linux
            subprocess.Popen(
                ["gnome-terminal", "--", "sh", "-c", "gcc temp.c -o temp && ./temp"]
            )

    def execute_cpp_code(self, code):
        # Save the code to a temporary file
        with open("temp.cpp", "w") as file:
            file.write(code)
        # Compile and run the C++ code in a new terminal
        if os.name == "nt":  # Windows
            subprocess.Popen(
                ["start", "cmd", "/k", "g++ temp.cpp -o temp && temp"], shell=True
            )
        else:  # macOS/Linux
            subprocess.Popen(
                ["gnome-terminal", "--", "sh", "-c", "g++ temp.cpp -o temp && ./temp"]
            )

    def execute_java_code(self, code):
        # Save the code to a temporary file
        with open("Main.java", "w") as file:
            file.write(code)
        # Compile and run the Java code in a new terminal
        if os.name == "nt":  # Windows
            subprocess.Popen(
                ["start", "cmd", "/k", "javac Main.java && java Main"], shell=True
            )
        else:  # macOS/Linux
            subprocess.Popen(
                ["gnome-terminal", "--", "sh", "-c", "javac Main.java && java Main"]
            )

    def execute_javascript_code(self, code):
        # Save the code to a temporary file
        with open("temp.js", "w") as file:
            file.write(code)
        # Run the JavaScript code in a new terminal
        if os.name == "nt":  # Windows
            subprocess.Popen(["start", "cmd", "/k", "node temp.js"], shell=True)
        else:  # macOS/Linux
            subprocess.Popen(["gnome-terminal", "--", "node", "temp.js"])

    def execute_php_code(self, code):
        # Save the code to a temporary file
        with open("temp.php", "w") as file:
            file.write(code)
        # Run the PHP code in a new terminal
        if os.name == "nt":  # Windows
            subprocess.Popen(["start", "cmd", "/k", "php temp.php"], shell=True)
        else:  # macOS/Linux
            subprocess.Popen(["gnome-terminal", "--", "php", "temp.php"])

    def execute_html_code(self, code):
        # Save the code to a temporary file
        with open("temp.html", "w") as file:
            file.write(code)
        # Open the HTML file in the default web browser
        webbrowser.open("file://" + os.path.abspath("temp.html"))

    def execute_csharp_code(self, code):
        # Save the code to a temporary file
        with open("Program.cs", "w") as file:
            file.write(code)
        # Compile and run the C# code in a new terminal
        if os.name == "nt":  # Windows
            subprocess.Popen(
                ["start", "cmd", "/k", "csc Program.cs && Program.exe"], shell=True
            )
        else:  # macOS/Linux
            subprocess.Popen(
                [
                    "gnome-terminal",
                    "--",
                    "sh",
                    "-c",
                    "csc Program.cs && mono Program.exe",
                ]
            )

    def clear_terminal(self, event=None):
        # Clear the system terminal (platform-dependent)
        if os.name == "nt":  # Windows
            os.system("cls")
        else:  # macOS/Linux
            os.system("clear")

    @staticmethod
    def download_file(url):
        webbrowser.open(url)

    def update_language_label(self):
        self.root.title(f"SCode {self.language_var.get()}")
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(
            tk.END, self.code_templates.get(self.language_var.get(), "")
        )
        self.highlight_syntax()

    def apply_syntax_highlighting(self):
        # Custom high-contrast color scheme
        custom_style = {
            "Token.Keyword": "#0000FF",  # Blue for keywords
            "Token.Name.Builtin": "#FF0000",  # Red for built-in functions
            "Token.Comment": "#008000",  # Green for comments
            "Token.String": "#FF00FF",  # Magenta for strings
            "Token.Operator": "#000000",  # Black for operators
            "Token.Literal.Number": "#800080",  # Purple for numbers
        }
        for token, color in custom_style.items():
            self.text_area.tag_configure(token, foreground=color)

    def zoom_text(self, event):
        # Increase or decrease font size based on Ctrl + Mouse Wheel direction
        if event.delta > 0:
            self.increase_font_size()
        else:
            self.decrease_font_size()

    def increase_font_size(self):
        font = self.text_area.cget("font")  # Get current font as a string
        font_family, font_size, font_style = font.split()
        new_size = int(font_size) + 1
        self.text_area.configure(font=(font_family, new_size, font_style))

    def decrease_font_size(self):
        font = self.text_area.cget("font")  # Get current font as a string
        font_family, font_size, font_style = font.split()
        new_size = max(int(font_size) - 1, 1)  # Ensure font size doesn't go below 1
        self.text_area.configure(font=(font_family, new_size, font_style))


if __name__ == "__main__":
    root = tk.Tk()
    TextEditor(root)
    root.mainloop()
