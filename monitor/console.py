from monitor.reader import list_collections, read_collection


class ConsoleView:
    def show_message(self, message):
        print(message)

    def show_menu(self, title, options):
        print(f"\n=== {title} ===")
        for number, label in options:
            print(f"{number}. {label}")

    def get_input(self, prompt):
        return input(prompt)


class MonitorConsole:
    def __init__(self, view, base_dir="data"):
        self.view = view
        self.base_dir = base_dir

    def run(self):
        while True:
            collections = list_collections(self.base_dir)
            if not collections:
                self.view.show_message("조회할 데이터가 없습니다.")
                return

            exit_number = len(collections) + 1
            options = [(i + 1, name) for i, name in enumerate(collections)]
            options.append((exit_number, "종료"))
            self.view.show_menu("컬렉션 목록", options)
            choice = self.view.get_input("번호를 선택하세요: ")

            if choice == str(exit_number):
                return

            index = self._parse_choice(choice, len(collections))
            if index is None:
                self.view.show_message("잘못된 입력입니다.")
                continue

            self._show_detail(collections[index])

    def _parse_choice(self, choice, count):
        try:
            number = int(choice)
        except ValueError:
            return None
        if number < 1 or number > count:
            return None
        return number - 1

    def _show_detail(self, name):
        while True:
            records = read_collection(name, self.base_dir)
            self.view.show_message(f"[{name}] {len(records)}건")
            for record in records:
                self.view.show_message(str(record))

            self.view.show_menu(f"컬렉션: {name}", [(1, "새로고침"), (2, "뒤로가기")])
            choice = self.view.get_input("번호를 선택하세요: ")

            if choice == "1":
                continue
            elif choice == "2":
                return
            else:
                self.view.show_message("잘못된 입력입니다.")
