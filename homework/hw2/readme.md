# HW2. Feature flag

Взяла приложение на Python из первой работы.
Копия с изменениями находится в hw2/app.

Добавила флаг new-greeting. По умолчанию он выключен.
Флаг хранится в памяти процесса. После перезапуска он снова выключен.
Для этой работы используется один Pod.

## Endpoint

| Запрос | Результат |
|---|---|
| GET /message | hello, если флаг выключен |
| GET /message | Hello, friend!, если флаг включен |
| GET /admin/feature?enabled=true | Включает флаг |
| GET /admin/feature?enabled=false | Выключает флаг |
| GET /feature | Показывает состояние new-greeting |

Неверное значение enabled возвращает HTTP 400.

## Тесты и CI

Команды ниже выполняются из корня репозитория.

```bash
python3 -m unittest discover -s homework/hw2/app -v
docker build --build-arg APP_VERSION=hw2 -t hw2-hello:v1 homework/hw2/app
```

В .github/workflows/ci.yml добавлен запуск на push и pull_request.
Workflow запускает тесты и собирает образ. Публикации в registry нет.

Локально тесты запускались в Python 3.12 через Docker:

```bash
docker run --rm -v "$PWD/homework/hw2/app:/tests:ro" -w /tests python:3.12-alpine python -m unittest discover -v
```

Результат: 3 теста прошли. Образ собран.
Проверены начальное состояние, включение, выключение и неверный параметр.
Переключение проверяется HTTP-запросами к одному процессу.

Логи: [тесты](evidence/tests.log), [сборка](evidence/build.log).

Результат GitHub Actions пока не получен.
Локальные проверки не заменяют запуск CI.

## Kubernetes

Использовала локальный кластер kind-hw1 из первой работы.
Проверка выполнена 8 декабря 2026 года.

```bash
kind load docker-image hw2-hello:v1 --name hw1
kubectl --context kind-hw1 apply -f homework/hw2/kubernetes/
kubectl --context kind-hw1 rollout status deployment/hello-hw2 --timeout=120s
kubectl --context kind-hw1 port-forward --address 127.0.0.1 service/hello-hw2 8082:80
```

Service имеет тип ClusterIP. Ingress и NodePort нет.
Административный endpoint доступен через локальный port-forward.
В интернет он не выставляется. Авторизации нет, это учебный пример.

В другом терминале:

```bash
kubectl --context kind-hw1 get pods -l app=hello-hw2 -o json > homework/hw2/evidence/pod-before.json
curl -sS http://127.0.0.1:8082/message
curl -sS http://127.0.0.1:8082/feature
curl -sS 'http://127.0.0.1:8082/admin/feature?enabled=true'
curl -sS http://127.0.0.1:8082/message
curl -sS http://127.0.0.1:8082/feature
curl -sS 'http://127.0.0.1:8082/admin/feature?enabled=false'
curl -sS http://127.0.0.1:8082/message
curl -sS http://127.0.0.1:8082/feature
kubectl --context kind-hw1 get pods -l app=hello-hw2 -o json > homework/hw2/evidence/pod-after.json
```

Ответы по порядку:

```json
{"message": "hello"}
{"new-greeting": false}
{"new-greeting": true}
{"message": "Hello, friend!"}
{"new-greeting": true}
{"new-greeting": false}
{"message": "hello"}
{"new-greeting": false}
```

Pod до и после: hello-hw2-7f858f9885-pjmcv.
UID до и после: 1e082c45-769e-4635-900b-290833c926d5.
Число перезапусков: 0 до и 0 после.
Идентификатор контейнера тоже не изменился.

Результаты: [HTTP-запросы](evidence/switch.log),
[Pod до](evidence/pod-before.json), [Pod после](evidence/pod-after.json).

## Вывод

Feature flag переключает поведение уже работающего приложения.
Новый код уже находится в образе. Для переключения новый релиз не нужен.

При выкладке новой версии меняется образ и создаются новые Pod.
В этой проверке образ, Pod и контейнер оставались теми же.

Флаг здесь действует только внутри одного процесса.
Для нескольких реплик понадобилось бы общее хранилище состояния.
