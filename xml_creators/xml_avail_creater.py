"""
Модуль для генерации XML файлов availability
"""

import os
import xml.etree.ElementTree as ET
from datetime import datetime, date
from calendar import monthrange
from typing import List, Optional
from xml.dom import minidom


def generate_availability_xmls(
        month: int,
        numb: int,
        aggregator_id: str,
        aggregator_name: str,
        object_id: str,
        object_name: str,
        equipment_id: str,
        equipment_name: str,
        flag: int,
        output_dir: str = "."
) -> List[str]:
    """
    Генерирует XML-файлы для каждого дня указанного месяца.

    Args:
        month: Номер месяца (1-12)
        numb: Порядковый номер макета
        aggregator_id: ID агрегатора
        aggregator_name: Имя агрегатора
        object_id: ID объекта
        object_name: Имя объекта
        equipment_id: ID оборудования
        equipment_name: Имя оборудования
        flag: Значение для узлов value (0 или 1)
        output_dir: Путь для сохранения файлов

    Returns:
        List[str]: Список путей к созданным файлам

    Raises:
        ValueError: Если флаг не 0 или 1, или месяц вне диапазона 1-12
    """
    # Проверка входных данных
    if flag not in (0, 1):
        raise ValueError("flag должен быть 0 или 1")

    if not 1 <= month <= 12:
        raise ValueError("month должен быть в диапазоне 1-12")

    # Определяем текущий год и количество дней в месяце
    current_year = datetime.now().year
    days_in_month = monthrange(current_year, month)[1]

    # Создаем директорию, если её нет
    os.makedirs(output_dir, exist_ok=True)

    created_files = []

    # Генерируем файлы для каждого дня месяца
    for day in range(1, days_in_month + 1):
        # Формируем дату в нужных форматах
        availability_date = f"{current_year}{month:02d}{day:02d}"

        # Текущее время для timestamp
        now = datetime.now()
        timestamp = f"{now.year}{now.month:02d}{now.day:02d}{now.hour:02d}{now.minute:02d}{now.second:02d}"

        # Создаем корневой элемент
        root = ET.Element("message", {"class": "availability"})

        # Элемент date
        date_elem = ET.SubElement(root, "date")
        timestamp_elem = ET.SubElement(date_elem, "timestamp")
        timestamp_elem.text = timestamp
        availability_date_elem = ET.SubElement(date_elem, "availability_date")
        availability_date_elem.text = availability_date

        # Элемент aggregator
        aggregator_elem = ET.SubElement(
            root,
            "aggregator",
            {"id": aggregator_id, "name": aggregator_name}
        )

        # Элемент object
        object_elem = ET.SubElement(
            aggregator_elem,
            "object",
            {"id": object_id, "name": object_name}
        )

        # value для object
        object_value = ET.SubElement(object_elem, "value")
        object_value.text = str(flag)

        # Элемент equipment
        equipment_elem = ET.SubElement(
            object_elem,
            "equipment",
            {"id": equipment_id, "name": equipment_name}
        )

        # value для equipment
        equipment_value = ET.SubElement(equipment_elem, "value")
        equipment_value.text = str(flag)

        # Формируем имя файла
        filename = f"availability_{aggregator_id}_{availability_date}_{numb}.xml"
        filepath = os.path.join(output_dir, filename)

        # Преобразуем дерево в строку с отступами для читаемости
        xml_str = ET.tostring(root, encoding="unicode")

        # Используем minidom для красивой форматировки
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="  ")

        # Удаляем первую строку с декларацией (<?xml version="1.0" ?>),
        # чтобы добавить свою с нужной кодировкой
        lines = pretty_xml.split('\n')
        if lines and lines[0].startswith('<?xml'):
            lines = lines[1:]
        pretty_xml = '\n'.join(lines)

        # Добавляем декларацию с кодировкой WINDOWS-1251
        final_xml = f'<?xml version="1.0" encoding="WINDOWS-1251" standalone="no"?>\n{pretty_xml}'

        # Сохраняем файл в кодировке WINDOWS-1251
        with open(filepath, 'w', encoding='cp1251') as f:
            f.write(final_xml)

        created_files.append(filepath)

    return created_files


# Пример использования:
if __name__ == "__main__":
    try:
        files = generate_availability_xmls(
            month=12,
            numb=1,
            aggregator_id="7730258012",
            aggregator_name="СберЭнерго",
            object_id="AR77302580120001", #AR77302580120001   AROR000225
            object_name="СберЭнерго №1", #СберЭнерго №1   Аттестационный объект для OR000225
            equipment_id="OR000225",
            equipment_name="ДЦ Арктика2",
            flag=1,
            output_dir="./xml_output"
        )
        print(f"Создано файлов: {len(files)}")
        for f in files:
            print(f"  - {f}")
    except Exception as e:
        print(f"Ошибка: {e}")

