from database import initialize_database
import finance


def ask_int(prompt):
    return int(input(prompt).strip())


def ask_amount(prompt="Сумма: "):
    value = float(input(prompt).replace(",", ".").strip())
    if value <= 0:
        raise ValueError("Сумма должна быть больше нуля.")
    return value


def choose_category(kind=None):
    categories = finance.get_categories(kind)
    if not categories:
        raise ValueError("Категорий пока нет.")
    print("\nКатегории:")
    for item in categories:
        print(f"{item['id']}. {item['name']} ({item['type']})")
    return ask_int("ID категории: ")


def choose_account():
    accounts = finance.get_accounts()
    print("\nСчета:")
    for item in accounts:
        print(f"{item['id']}. {item['name']} ({item['currency']})")
    return ask_int("ID счёта: ")


def show_transactions(rows):
    if not rows:
        print("Операций пока нет.")
        return
    print("\nID | Дата | Тип | Категория | Сумма | Счёт | Описание")
    print("-" * 85)
    for row in rows:
        sign = "+" if row["type"] == "income" else "-"
        print(
            f"{row['id']} | {row['date']} | {row['type']} | "
            f"{row['category']} | {sign}{row['amount']:.2f} | "
            f"{row['account']} | {row['description']}"
        )


def add_operation(kind):
    amount = ask_amount()
    description = input("Описание: ")
    category_id = choose_category(kind)
    account_id = choose_account()
    tx_date = input("Дата ГГГГ-ММ-ДД (Enter — сегодня): ").strip() or None
    finance.add_transaction(amount, description, kind, category_id, account_id, tx_date)
    print("Операция добавлена!")


def edit_operation():
    tx_id = ask_int("ID операции для редактирования: ")
    show_transactions(finance.list_transactions())
    amount = ask_amount()
    description = input("Новое описание: ")
    category_id = choose_category()
    account_id = choose_account()
    tx_date = input("Новая дата ГГГГ-ММ-ДД: ").strip()
    finance.update_transaction(tx_id, amount, description, category_id, account_id, tx_date)
    print("Операция обновлена!")


def filter_operations():
    print("Оставьте поле пустым, если фильтр не нужен.")
    category_text = input("ID категории: ").strip()
    start_date = input("Дата с (ГГГГ-ММ-ДД): ").strip() or None
    end_date = input("Дата по (ГГГГ-ММ-ДД): ").strip() or None
    category_id = int(category_text) if category_text else None
    show_transactions(finance.list_transactions(category_id, start_date, end_date))


def menu():
    initialize_database()
    while True:
        print("""
====== PERSONAL FINANCE TRACKER ======
1. Добавить доход
2. Добавить расход
3. Показать все операции
4. Редактировать операцию
5. Удалить операцию
6. Фильтр по категории и датам
7. Показать доходы, расходы и баланс
8. Расходы по категориям
9. Количество операций по категориям
10. Добавить категорию
11. Добавить счёт
0. Выход
""")
        choice = input("Выберите действие: ").strip()
        try:
            if choice == "1":
                add_operation("income")
            elif choice == "2":
                add_operation("expense")
            elif choice == "3":
                show_transactions(finance.list_transactions())
            elif choice == "4":
                edit_operation()
            elif choice == "5":
                tx_id = ask_int("ID операции для удаления: ")
                finance.delete_transaction(tx_id)
                print("Операция удалена!")
            elif choice == "6":
                filter_operations()
            elif choice == "7":
                income, expenses, balance = finance.get_totals()
                print(f"Доходы: {income:.2f} UAH")
                print(f"Расходы: {expenses:.2f} UAH")
                print(f"Баланс: {balance:.2f} UAH")
            elif choice == "8":
                for row in finance.expenses_by_category():
                    print(f"{row['name']}: {row['total_expenses']:.2f}")
            elif choice == "9":
                for row in finance.transaction_counts_by_category():
                    print(f"{row['name']}: {row['transactions_count']}")
            elif choice == "10":
                name = input("Название категории: ")
                kind = input("Тип (income/expense): ").strip().lower()
                finance.add_category(name, kind)
                print("Категория добавлена!")
            elif choice == "11":
                name = input("Название счёта: ")
                currency = input("Валюта (Enter — UAH): ").strip() or "UAH"
                finance.add_account(name, currency)
                print("Счёт добавлен!")
            elif choice == "0":
                print("До свидания!")
                break
            else:
                print("Нет такого пункта меню.")
        except (ValueError, TypeError) as error:
            print(f"Ошибка ввода: {error}")
        except Exception as error:
            # В реальном приложении здесь можно записывать подробности в лог.
            print(f"Не удалось выполнить операцию: {error}")


if __name__ == "__main__":
    menu()
