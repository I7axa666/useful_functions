import pandas as pd
import os
from pathlib import Path
from datetime import datetime
import warnings


def read_report_file(file_path):
    """
        Чтение файла отчета и извлечение базовой информации

        Args:
            file_path: путь к файлу .xlsx

        Returns:
            dict: словарь с данными файла
    """
    warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

    try:
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")

        preview_df = pd.read_excel(
            file_path,
            sheet_name='Отчёт',
            header=None,
            nrows=20,
            engine="openpyxl"
        )

        mask = preview_df.astype(str).apply(lambda x: x.str.contains('Дата', na=False)).any(axis=1)

        # Получаем индекс первой подходящей строки
        if not mask.any():
            raise ValueError("Не найден заголовок с 'Дата' в первых 50 строках файла.")

        header_row_index = mask.idxmax()

        data_df = pd.read_excel(
            file_path,
            sheet_name='Отчёт',
            header=header_row_index,  # Указываем найденную строку как заголовок
            engine="openpyxl"  # Явно указываем движок
        )

        data_df = data_df.dropna(how='all').reset_index(drop=True)
        # Преобразуем даты
        date_col_name = None
        for col in data_df.columns:
            if isinstance(col, str) and 'Дата' in col:
                date_col_name = col
                break

        if not date_col_name:
            raise ValueError("Не удалось найти колонку с датой в заголовках таблицы.")

        data_df[date_col_name] = pd.to_datetime(
            data_df[date_col_name],
            errors='coerce',
            format='%Y-%m-%d',
        )

        # Удаляем строки, где дата не распозналась (мусор, технические строки)
        initial_count = len(data_df)
        data_df = data_df.dropna(subset=[date_col_name])

        # if len(data_df) < initial_count:
        #     print(f"Удалено {initial_count - len(data_df)} строк с некорректными датами.")

        # Переименовываем колонку в стандартное 'Дата' для удобства дальнейшей работы
        data_df.rename(columns={date_col_name: 'Дата'}, inplace=True)

        data_df['Дата'] = pd.to_datetime(data_df['Дата'])

        # Извлекаем информацию об объекте из первой строки
        first_row = data_df.iloc[0]
        object_name = first_row['Агрегированный\nобъект управления']
        planned_volume = float(first_row[
            'Плановый\nобъём снижения потребления,\nраспределенный по отношению к\nсовокупности объектов\nрегулирования'
                               ])
        # Получаем уникальные даты
        unique_dates = data_df['Дата'].unique()

        return {
            'dataframe': data_df,
            'object_name': object_name,
            'planned_volume': planned_volume,
            'unique_dates': unique_dates,
            'file_name': Path(file_path).name
        }

    except Exception as e:
        print(f"Ошибка при чтении файла {file_path}: {str(e)}")
        return None


if __name__ == '__main__':
    data = read_report_file(
        r'C:\Users\psolovey.GSN07\Downloads\AOGRENCO АО «РУС»\AR97042197650029_РУС №29_2026.07.01-2026.07.14.xlsx'
    )

