import tkinter as tk
import sys

root = tk.Tk()

print("Python:", sys.version)
print("Tk:", root.tk.call("info", "patchlevel"))

root.destroy()