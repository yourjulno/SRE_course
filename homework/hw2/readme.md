# HW2. Feature flag

Приложение из HW1 дополнено флагом `new-greeting`.
По умолчанию он выключен. Состояние хранится в памяти одного Pod.
`GET /feature` показывает состояние. После перезапуска флаг сбрасывается.

## Тесты и CI

Команды из корня репозитория:

```bash
python3 -m unittest discover -s homework/hw2/app -v
docker build --build-arg APP_VERSION=hw2 -t hw2-hello:v1 homework/hw2/app
```

Локально в Python 3.12 прошли 3 теста: начальное состояние, переключение и неверный параметр.
Образ собран. Логи: [тесты](evidence/tests.log), [сборка](evidence/build.log).

Workflow `.github/workflows/ci.yml` запускает тесты и сборку на push и pull_request.
[GitHub Actions](https://github.com/yourjulno/SRE_course/actions/runs/48092786517): тесты и сборка прошли.

## Проверка в Kubernetes

Локальный кластер из HW1. Service типа ClusterIP.
Доступ через localhost, endpoint не выставлен в интернет.

```bash
kind load docker-image hw2-hello:v1 --name hw1
kubectl --context kind-hw1 apply -f homework/hw2/kubernetes/
kubectl --context kind-hw1 rollout status deployment/hello-hw2 --timeout=120s
kubectl --context kind-hw1 port-forward --address 127.0.0.1 service/hello-hw2 8082:80
```

В другом терминале:

```bash
kubectl --context kind-hw1 get pods -l app=hello-hw2 -o json > homework/hw2/evidence/pod-before.json
curl -sS http://127.0.0.1:8082/message
curl -sS 'http://127.0.0.1:8082/admin/feature?enabled=true'
curl -sS http://127.0.0.1:8082/message
curl -sS 'http://127.0.0.1:8082/admin/feature?enabled=false'
curl -sS http://127.0.0.1:8082/message
kubectl --context kind-hw1 get pods -l app=hello-hw2 -o json > homework/hw2/evidence/pod-after.json
```

Ответы по порядку:

```json
{"message": "hello"}
{"new-greeting": true}
{"message": "Hello, friend!"}
{"new-greeting": false}
{"message": "hello"}
```

До и после переключений:

- Pod: `hello-hw2-7f858f9885-pjmcv`.
- UID: `1e082c45-769e-4635-900b-290833c926d5`.
- Перезапуски: 0. Контейнер тот же.

Доказательства: [HTTP-запросы](evidence/switch.log), [Pod до](evidence/pod-before.json), [Pod после](evidence/pod-after.json).

## Вывод

Feature flag переключает готовое поведение без сборки образа и перезапуска Pod.
Выкладка новой версии меняет образ и заменяет Pod.
