from pathlib import Path

from useful_functions.fact_checker.analyze_events import analyze_events
from useful_functions.fact_checker.calculate_readness import calculate_readiness
from useful_functions.fact_checker.read_report_file import read_report_file


def run_fact_checker(path_to_folder):

    folder_path = Path(path_to_folder)

    xlsx_files = [
        f for f in folder_path.iterdir()
        if f.is_file()
        and f.suffix.lower() == '.xlsx'
        and not f.name.startswith('~')
    ]

    if not folder_path.exists() or not folder_path.is_dir():
        print(f"Папка не найдена или не является директорией: {folder_path}")
        return

    for file_path in xlsx_files:
        data_report = read_report_file(file_path.absolute())
        readness = calculate_readiness(data_report)
        events_data = analyze_events(data_report['dataframe'], data_report['unique_dates'])


if __name__ == "__main__":
    run_fact_checker(r"C:\Users\psolovey.GSN07\Downloads\AOGRENCO АО «РУС»")
