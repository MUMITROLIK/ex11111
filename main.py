import sys
import json
from PyQt6 import QtWidgets, uic
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMessageBox

DATA_FILE = "tasks.json"


class MainApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        uic.loadUi("MainWindow.ui", self)

        self.actionNew.triggered.connect(self.add_new_task)
        self.actionDelete.triggered.connect(self.delete_task)
        self.actionSave.triggered.connect(self.save_tasks)

        self.taskList.currentItemChanged.connect(self.load_selected_task)
        self.load_tasks()

    def add_new_task(self):
        name = self.editName.text().strip()
        date = self.editDate.date().toString(Qt.DateFormat.ISODate)
        priority = self.editPriority.currentText()

        if not name:
            QMessageBox.warning(self, "Помилка", "Поле повинно бути заповненим")
            return

        item_text = f"{name} — {priority} — {date}"
        self.taskList.addItem(item_text)
        self.taskList.setCurrentRow(self.taskList.count() - 1)


    def load_selected_task(self, item):
        if item is None:
            return

        text = item.text()
        parts = [p.strip() for p in text.split("—")]

        if len(parts) < 3:
            return

        name, priority, date = parts

        self.editName.setText(name)

        from PyQt6.QtCore import QDate
        try:
            y, m, d = map(int, date.split("-"))
            self.editDate.setDate(QDate(y, m, d))
        except:
            pass

        index = self.editPriority.findText(priority)
        if index >= 0:
            self.editPriority.setCurrentIndex(index)


    def update_selected_item(self):
        item = self.taskList.currentItem()
        if item is None:
            return

        name = self.editName.text().strip()
        date = self.editDate.date().toString(Qt.DateFormat.ISODate)
        priority = self.editPriority.currentText()

        item.setText(f"{name} — {priority} — {date}")


    def delete_task(self):
        item = self.taskList.currentItem()
        if item is None:
            return

        row = self.taskList.row(item)
        self.taskList.takeItem(row)

    def save_tasks(self):
        tasks = []
        for i in range(self.taskList.count()):
            text = self.taskList.item(i).text()
            name, priority, date = [p.strip() for p in text.split("—")]

            tasks.append({
                "name": name,
                "priority": priority,
                "date": date
            })

        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4, ensure_ascii=False)

        QMessageBox.information(self, "OK", "Дані збережені")


    def load_tasks(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                tasks = json.load(f)

            for t in tasks:
                text = f"{t['name']} — {t['priority']} — {t['date']}"
                self.taskList.addItem(text)

        except FileNotFoundError:
            pass


    def closeEvent(self, event):
        reply = QMessageBox.question(
            self,
            "Вийти",
            "Зберегти перед виходом?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No |
            QMessageBox.StandardButton.Cancel
        )

        if reply == QMessageBox.StandardButton.Cancel:
            event.ignore()
        elif reply == QMessageBox.StandardButton.Yes:
            self.save_tasks()
            event.accept()
        else:
            event.accept()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec())
