import os
import json
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text
from data import Monday, Tuesday, Wednesday, Thursday, Friday, time_sh

HOMEWORK_FILE = "homework.json"
DAYS_RU = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница"]
SCHEDULE_DATA = [Monday, Tuesday, Wednesday, Thursday, Friday]

console = Console()

def load_homework():
    if not os.path.exists(HOMEWORK_FILE):
        return {}
    try:
        with open(HOMEWORK_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}

def save_homework(homework):
    with open(HOMEWORK_FILE, 'w', encoding='utf-8') as f:
        json.dump(homework, f, ensure_ascii=False, indent=4)

def display_main_view():
    os.system('cls' if os.name == 'nt' else 'clear')
    console.print("[bold cyan]Расписание на неделю[/bold cyan]", justify="center")
    
    current_weekday = datetime.now().weekday()

    schedule_table = Table(show_header=True, header_style="bold magenta")
    schedule_table.add_column("№", style="dim", width=3)
    schedule_table.add_column("Время", width=12)

    for i, day_name in enumerate(DAYS_RU):
        if i == current_weekday:
            schedule_table.add_column(day_name, justify="center", style="green", header_style="bold green")
        else:
            schedule_table.add_column(day_name, justify="center")

    for i in range(8):
        lesson_num = i + 1
        row_data = [str(lesson_num), time_sh[i]]
        for day_index, day_schedule in enumerate(SCHEDULE_DATA):
            lesson = day_schedule.get(lesson_num, "")
            if day_index == current_weekday:
                 row_data.append(f"[green]{lesson}[/green]")
            else:
                row_data.append(lesson)
        schedule_table.add_row(*row_data)
    
    console.print(schedule_table)
    
    homework = load_homework()
    if homework:
        homework_content = ""
        for subject, task in homework.items():
            homework_content += f"[bold]{subject}[/bold]: {task}\n"
        
        console.print(Panel(homework_content.strip(), title="[bold green]Выписка домашки[/bold green]", border_style="green"))
    else:
        console.print(Panel("Домашних заданий пока нет.", title="[bold green]Выписка домашки[/bold green]", border_style="green"))


def add_homework_for_day(day_index):
    day_schedule = SCHEDULE_DATA[day_index]
    day_name = DAYS_RU[day_index]

    if not day_schedule:
        console.print(f"\n[bold yellow]В {day_name.lower()} уроков нет.[/bold yellow]")
        Prompt.ask("Нажмите Enter для продолжения...")
        return

    while True:
        console.print(f"\n[bold]Выберите предмет для добавления ДЗ на {day_name}:[/bold]")
        for num, lesson in day_schedule.items():
            console.print(f"{num}. {lesson}")

        try:
            choice = int(Prompt.ask("\nВведите номер предмета (или 0 для выхода)"))
            if choice == 0:
                break
            if choice not in day_schedule:
                console.print("[bold red]Неверный номер предмета. Попробуйте снова.[/bold red]")
                continue
            
            subject = day_schedule[choice]
            task = Prompt.ask(f"Введите ДЗ для предмета '[bold cyan]{subject}[/bold cyan]'")
            
            homework = load_homework()
            homework[subject] = task
            save_homework(homework)
            
            console.print(f"[bold green]✔ ДЗ для '{subject}' сохранено![/bold green]")

        except ValueError:
            console.print("[bold red]Пожалуйста, введите число.[/bold red]")
            continue

        if not Confirm.ask(f"\nХотите добавить еще ДЗ на {day_name}?"):
            break

def main():
    while True:
        display_main_view()
        
        if Confirm.ask("\n[bold]Добавить/изменить ДЗ?[/bold]"):
            choice = Prompt.ask(
                "Добавить ДЗ на [bold](с)[/bold]егодня или [bold](в)[/bold]ыбрать день?",
                choices=["с", "в"],
                default="с"
            ).lower()

            if choice == 'с':
                current_weekday = datetime.now().weekday()
                if current_weekday >= 5:
                    console.print("\n[bold red]Сегодня выходной. Выберите другой день.[/bold red]")
                    Prompt.ask("Нажмите Enter для продолжения...")
                    continue
                add_homework_for_day(current_weekday)
            elif choice == 'в':
                console.print("\n[bold]Выберите день недели:[/bold]")
                for i, day in enumerate(DAYS_RU):
                    console.print(f"{i+1}. {day}")
                
                try:
                    day_choice = int(Prompt.ask("Введите номер дня", choices=[str(i) for i in range(1, 6)]))
                    add_homework_for_day(day_choice - 1)
                except ValueError:
                    console.print("[bold red]Неверный ввод.[/bold red]")
                    Prompt.ask("Нажмите Enter для продолжения...")
        else:
            console.print("\n[bold yellow]До свидания![/bold yellow]")
            break

if __name__ == "__main__":
    main()

