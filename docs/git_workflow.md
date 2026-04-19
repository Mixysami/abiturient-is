# Git-процесс и ветвление

## 1. Назначение веток

- `main` — стабильная версия проекта;
- `develop` — интеграционная ветка;
- `feature/requirements` — разработка и уточнение требований;
- `feature/design` — проектирование архитектуры и моделей;
- `feature/backend` — разработка backend и API;
- `feature/frontend` — разработка web-интерфейса;
- `feature/testing` — тестирование;
- `feature/docs` — документация;
- `release/v1.0` — подготовка релиза версии 1.0.

## 2. Команды создания веток

```bash
git init
git add .
git commit -m "Initial commit"

git branch -M main
git checkout -b develop

git checkout -b feature/requirements
git checkout develop

git checkout -b feature/design
git checkout develop

git checkout -b feature/backend
git checkout develop

git checkout -b feature/frontend
git checkout develop

git checkout -b feature/testing
git checkout develop

git checkout -b feature/docs
git checkout develop

git checkout -b release/v1.0
```

## 3. Общие правила

1. Разработка выполняется в `feature/*` ветках.
2. Слияние функциональных веток выполняется в `develop` через Pull Request.
3. Ветка `release/v1.0` формируется из `develop` после завершения тестирования.
4. Ветка `main` обновляется только после приемки релиза.
