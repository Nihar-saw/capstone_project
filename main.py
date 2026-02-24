import tkinter as tk
from gui import App

def main():
    root = tk.Tk()
    # Apply high DPI awareness for Windows if possible
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
        
    app = App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
