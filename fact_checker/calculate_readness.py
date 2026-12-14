def calculate_readiness(data):
    """
    Расчет готовности по дням

    Args:
        data: Data с данными отчета

    Returns:
        dict: словарь с результатами готовности
    """
    readiness_results = {}
    readiness_questions = []
    data_df = data['dataframe']
    for date in data['unique_dates']:
        # Фильтруем данные по дате
        day_data = data_df[data_df['Дата'] == date]

        # Проверяем столбец G (индекс 6, так как колонки начинаются с 0)
        g_values = day_data.iloc[:, 6]  # столбец G
        # Проверяем, все ли значения в G равны 0
        all_zero = (g_values == 0).all()
        any_zero = (g_values == 0).any()
        any_positive = (g_values > 0).any()

        if all_zero:
            # Все значения = 0 - день не готов
            readiness_results[date] = {
                'status': 'not_ready',
                'value': 0,
                'note': None
            }
        elif any_positive and any_zero:
            # Часть значений > 0, часть = 0 - вопрос по готовности
            readiness_results[date] = {
                'status': 'question',
                'value': '?',
                'note': f"Вопрос по готовности {date.strftime('%d.%m.%Y')}"
            }
            readiness_questions.append(date.strftime('%d.%m.%Y'))
        else:
            # Все значения > 0 - день готов
            readiness_results[date] = {
                'status': 'ready',
                'value': 1,
                'note': None
            }

    # Считаем общее количество готовых дней
    ready_days = sum(1 for r in readiness_results.values() if r['status'] == 'ready')
    question_days = sum(1 for r in readiness_results.values() if r['status'] == 'question')

    return {
        'results': readiness_results,
        'ready_count': ready_days,
        'question_count': question_days,
        'questions_list': readiness_questions
    }
