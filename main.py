from monitor.console import ConsoleView, MonitorConsole


def main():
    view = ConsoleView()
    console = MonitorConsole(view)
    console.run()


if __name__ == "__main__":
    main()
