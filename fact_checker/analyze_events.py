
def analyze_events(data_df, unique_dates):
    """
        Анализ событий (разгрузок) по дням

        Args:
            data_df: DataFrame с данными отчета
            unique_dates: список уникальных дат

        Returns:
            dict: словарь с результатами анализа событий
    """
    events_results = {}

    for date in unique_dates:
        day_data = data_df[data_df['Дата'] == date]

        # Столбцы J (индекс 9) и K (индекс 10)
        j_values = day_data.iloc[:, 9]  # столбец J - фактический объем
        k_values = day_data.iloc[:, 10]  # столбец K - показатель неготовности

        # Проверяем, было ли событие (хотя бы одно значение > 0 в J или K)
        has_event = ((j_values > 0) | (k_values > 0)).any()
