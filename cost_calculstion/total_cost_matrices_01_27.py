import csv
from _pydecimal import Decimal


def calculate_total_cost(
        price,
        contractual_volume,
        availability_days,
        total_days,
        reduction_hours,
        successful_discharge,
        total_discharge,
        total_events
):
    unsuccessful_discharge = total_discharge - successful_discharge
    # Проверка входных данных
    if total_events > 5:
        raise ValueError("Количество событий за месяц не может быть больше 5.")
    if successful_discharge + unsuccessful_discharge > total_events:
        raise ValueError("Сумма успешных и неуспешных разгрузок не может превышать общее количество событий.")
    if availability_days > total_days:
        raise ValueError("Количество дней готовности не может быть больше общего количества дней.")

    # Расчет распределенного объема на событие
    distributed_volume = (contractual_volume * (successful_discharge + unsuccessful_discharge)) / max(1, (successful_discharge + unsuccessful_discharge))
    # print(f'distributed_volume={distributed_volume}')

    # Расчет недопоставки
    # k_part = round(1.25 / 1.5 * (total_discharge / total_events), 4)
    # k_part = round(
    #     1.25 / 1.5 * (total_discharge / total_events) ** (0.85 * (total_days - availability_days) / total_days) * (
    #                 1 - 0.5 * (total_days - availability_days) / total_days), 4)
    # print(
    #     f'total_discharge={total_discharge}',
    #     f'total_events={total_events}',
    #     f'total_days={total_days}',
    #     f'availability_days={availability_days}',
    #
    #     sep='\n'
    # )

    k_part = round(
        (total_discharge / total_events) ** (0.85 * (total_days - availability_days) / total_days) * (
                1 - 0.5 * (total_days - availability_days) / total_days)
        , 4)
    # print(f'k_part={k_part}')

    delta_5 = round(
        Decimal(repr(k_part)) * Decimal("1.5") * Decimal(repr(max(0, distributed_volume))), 4
    )
    # print(f'delta_5={delta_5}')

    undersupply_1 = round((delta_5 * unsuccessful_discharge * reduction_hours) / max(1, (total_discharge * reduction_hours)), 4)
    # print(f'undersupply_1={undersupply_1}')

    delta_2_1 = 1.05 * contractual_volume
    undersupply_2 = round(delta_2_1 * (total_days - availability_days) / total_days, 4)
    # print(f'undersupply_2={undersupply_2}')

    undersupply = round((Decimal(undersupply_1) + Decimal(undersupply_2)), 4)
    # print(f'undersupply={undersupply}')

    # Расчет фактически исполненного объема
    k_demand = total_discharge / total_events

    actual_volume = round(max(0, Decimal(k_demand) * (Decimal(distributed_volume) - undersupply)), 4)
    # print(f'actual_volume={actual_volume}')

    # Расчет совокупной стоимости услуг
    if actual_volume == 0:
        if undersupply < contractual_volume:
            return 0
        fine_amount = undersupply - contractual_volume
        # print(f'fine_amount={fine_amount}')

        total_cost = round(-1 * Decimal(fine_amount) * Decimal(reduction_hours) / 4 * Decimal(price), 2)
    else:
        # print(f'actual_volume={actual_volume}')
        if actual_volume < 0.05: actual_volume = 0
        # print(f'actual_volume={actual_volume}')

        total_cost = round(Decimal(actual_volume) * Decimal(reduction_hours) / 4 * Decimal(price), 2)

    return total_cost


def financial_result_matrices(price, contractual_volume, availability_days, total_days, reduction_hours, total_events,
                              successful_discharge, total_sent_discharge, unavailability_days, unavailability_in_command=0):
    results = []
    if total_sent_discharge == 0:
        successful_discharge = 0
    unsuccessful_discharge = total_sent_discharge - successful_discharge
    possible_discharge_numb = total_events - unavailability_in_command
    available_days_with_event = 0
    # Перебор возможного количества разгрузок
    for total in range(total_sent_discharge, possible_discharge_numb + 1):
        posible_successful_discharge = total - unsuccessful_discharge
        # Перебираем общее количество разрядов
        for successful in range(successful_discharge, posible_successful_discharge + 1):
            # Пропускаем итерацию, если успешных разрядов больше, чем общих
            if successful > total:
                continue

            # Формируем ключ для текущей комбинации успешных/общих разрядов
            key = f"{successful}/{total}"
            costs = []
            # print(key)
            # Перебираем количество доступных дней
            for available_days in range(availability_days, total_days + 1 - unavailability_days):
                possible_days = total_days - total_events + total - unavailability_days + unavailability_in_command
                # Проверяем условия для расчета стоимости
                if available_days < total or available_days > possible_days or available_days < availability_days + available_days_with_event:
                    total_cost = "-"
                else:
                    # Вычисляем общую стоимость
                    total_cost = round(calculate_total_cost(
                        price=price,
                        contractual_volume=contractual_volume,
                        availability_days=available_days,
                        total_days=total_days,
                        reduction_hours=reduction_hours,
                        successful_discharge=successful,
                        total_discharge=total,
                        total_events=total_events
                    ), 0)
                # Добавляем результат в список
                costs.append({available_days: total_cost})

            # Добавляем текущий результат в общий список
            results.append({key: costs})
        available_days_with_event += 1
    # print(results)
    return results


# Пример вызова функции
data = financial_result_matrices(
    price=100000, # 770185.75
    contractual_volume=1,
    availability_days=0, # дни готовности
    unavailability_days=0, # дни неготовности
    total_days=22,
    reduction_hours=4,
    successful_discharge=0, # успешные разгрузки
    unavailability_in_command=0, # неготовности в день события
    total_sent_discharge=0, # количество направленных команд
    total_events=5
)

# pprint.pp(data)

column_headers = ["Разгрузки"]
first_values_list = next(iter(data[0].values()))
for value_dict in first_values_list:
    # Поскольку в каждом словаре только один элемент, извлекаем ключ
    column_headers.extend(value_dict.keys())
# print(column_headers)

with open("../New_Matrix.csv", mode="w", newline='', encoding="utf-8-sig") as file:
    writer = csv.writer(file, delimiter=';') # Используем точку с запятой как разделитель

    # Записываем заголовки
    writer.writerow(column_headers)

    # Проходим по каждому элементу в списке
    for entry in data:
        for key, values in entry.items():
            # Создаем строку, начиная с ключа первого уровня
            row = [f"'{key}"]
            # Добавляем значения, заменяя '-' на пустую строку
            for value_dict in values:
                for _, value in value_dict.items():
                    row.append(int(value) if value != '-' else '')
            # Записываем строку в CSV
            writer.writerow(row)

print("New_Matrix.csv is done")

