| Свойство | pipeline_deque | pipeline_functional |
| --- | --- | --- |
| Инструменты | list comprehension, deque | filter, map, lambda |
| Тип результата | deque (очередь, берём popleft) | список |
| Читаемость | отбор и преобразование в одном выражении | три отдельных шага, каждый назван |
| Вычисление | список строится сразу | filter и map ленивые |
| Сортировка | created_date, enrollment_id | created_date, enrollment_id |
| Мутация исходных данных | нет (проверено deepcopy) | нет (проверено deepcopy) |
| Результат | одинаковый (проверено сравнением) | одинаковый (проверено сравнением) |