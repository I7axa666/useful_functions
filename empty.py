from _pydecimal import Decimal, ROUND_HALF_UP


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
    print(
        f'total_discharge={total_discharge}',
        f'total_events={total_events}',
        f'total_days={total_days}',
        f'availability_days={availability_days}',

        sep='\n'
    )

    k_part = round(
        (total_discharge / total_events) ** (0.85 * (total_days - availability_days) / total_days) * (
                1 - 0.5 * (total_days - availability_days) / total_days)
        , 4)
    print(f'k_part={k_part}')

    delta_5 = round(
        Decimal(repr(k_part)) * Decimal("1.5") * Decimal(repr(max(0, distributed_volume))), 4
    )
    print(f'delta_5={delta_5}')

    undersupply_1 = round((delta_5 * unsuccessful_discharge * reduction_hours) / max(1, (total_discharge * reduction_hours)), 4)
    print(f'undersupply_1={undersupply_1}')

    delta_2_1 = 1.05 * contractual_volume
    undersupply_2 = round(delta_2_1 * (total_days - availability_days) / total_days, 4)
    # print(f'undersupply_2={undersupply_2}')

    undersupply = round((Decimal(undersupply_1) + Decimal(undersupply_2)), 4)
    print(f'undersupply={undersupply}')

    # Расчет фактически исполненного объема
    k_demand = total_discharge / total_events

    actual_volume = round(max(0, Decimal(k_demand) * (Decimal(distributed_volume) - undersupply)), 4)
    print(f'actual_volume={actual_volume}')

    # Расчет совокупной стоимости услуг
    if actual_volume == 0:
        if undersupply < contractual_volume:
            return 0
        fine_amount = undersupply - contractual_volume
        # print(f'fine_amount={fine_amount}')

        total_cost = round(-1 * Decimal(fine_amount) * Decimal(reduction_hours) / 4 * Decimal(price), 2)
    else:
        print(f'actual_volume={actual_volume}')
        if actual_volume < 0.05: actual_volume = 0
        print(f'actual_volume={actual_volume}')

        total_cost = round(Decimal(actual_volume) * Decimal(reduction_hours) / 4 * Decimal(price), 2)

    return total_cost


data = calculate_total_cost(
    price=770185.75,
    contractual_volume=1,
    availability_days=10, # дни готовности
    total_days=20,
    reduction_hours=4,
    successful_discharge=2, # успешные разгрузки
    total_discharge=2,
    total_events=5,

)


print(data)
