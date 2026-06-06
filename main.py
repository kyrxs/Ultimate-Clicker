from clicker_engine import ProEngine
from ui import ProApp

def main():
    engine = ProEngine()
    engine.start_loop()
    
    app = ProApp(engine)
    app.mainloop()

if __name__ == "__main__":
    main()