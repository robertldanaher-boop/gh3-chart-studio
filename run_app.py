# The GUI import stays inside the guard: scan worker processes (multiprocessing
# "spawn" on Windows) re-import this file and must not load Qt or open a window.
if __name__ == '__main__':
    from gh3studio.gui import main
    main()
