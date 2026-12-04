# Guarded so worker processes that re-import the main module never start the GUI.
if __name__ == '__main__':
    from .gui import main
    main()
