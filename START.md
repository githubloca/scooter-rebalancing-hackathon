# Старт проекта по самокатам

Нужен Python 3.10+. Распакуйте общий `benchmarks_v2.zip` так, чтобы `benchmark.py` лежал в `.local/benchmarks_v2/`. Из корня проекта запустите:

```powershell
python kickoff.py smoke
python kickoff.py solve fixtures/edge_closure_detour.json --output outputs/closure.json
python kickoff.py check fixtures/edge_closure_detour.json outputs/closure.json --metrics outputs/closure.metrics.json
```

`smoke` проверяет опубликованный пример: 8 минут, 4,9 км, дефицит 0. `solve` заработает после реализации трёх командных модулей. Для демо в SOS загрузите один и тот же Case, Solution и сохранённый `outputs/closure.reroutes.json`.

## Общие сигнатуры

```python
Router(case: Case)
Router.find(start: str, goal: str, closed_ids: frozenset[str] = frozenset()) -> PathResult | None
build_stop_plan(case: Case, router: Router) -> StopPlan
execute_plan(case: Case, stop_plan: StopPlan, router: Router) -> SimulationResult
```

Дороги направленные. Маршрутизатор использует `travel_minutes[case["period"]]`, суммирует `distance_km`, возвращает пустой путь для совпадающих узлов и `None` для недостижимой цели. Планировщик отдаёт список `Stop` для каждого фургона, резервирует избытки и дефициты и соблюдает вместимость. Станции связаны с узлами через `node_id`.

Симуляция учитывает параллельные поездки, общий запас на станциях и срок. При закрытии ребра первым делом проверяется момент въезда. Если фургон уже едет по закрывающемуся ребру, он продолжает до следующего узла. В решение записывается весь фактический путь между остановками, включая ранее пройденные дороги, в `edge_ids`. Для остановки в текущем узле в `edge_ids` нужен `[]`. На остановках сначала выгрузка, потом погрузка.

`SimulationResult.solution` содержит только `routes`. В каждом маршруте `truck_id` и `stops`. Журнал объезда сохраняется отдельно. Поля события: `at_minute`, `truck_id`, `node_id`, `station_id`, `closed_edge_ids`, `old_edge_ids`, `new_edge_ids`. Старый и новый путь относятся к оставшейся части участка от узла перестроения.

## Рабочий цикл

Участник 1 проверяет и сливает изменения. Участники 2–4 владеют `dispatch.py`, `routing.py` и `simulation.py` соответственно. Участник 5 отвечает за замеры и демонстрацию. Свой промпт и отдельные проверки лежат в [архивах для команды](https://github.com/githubloca/scooter-rebalancing-hackathon/releases/tag/team-workflow). В PR укажите команду запуска, реальный результат и ограничения.
