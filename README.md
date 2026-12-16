<p align="center">
  <img src="docs/majestic.png" width="202" alt="Majestic AI">
</p>

# Majestic RAG

Чат-бот отвечает на вопросы о правилах Majestic RP и законах штата Сан-Андреас на сервере New York. Он находит нужные фрагменты документов и формулирует ответ со ссылками на источники.

![Главная страница чата Majestic RAG с примерами вопросов](docs/home.png)

## Запуск

Для генерации ответов нужен [ключ OpenRouter](https://openrouter.ai/keys). Запросы к модели платные. При первом запуске приложение скачает около 3,8 ГБ моделей для поиска.

Склонируйте репозиторий и перейдите в папку проекта.

```bash
git clone https://github.com/grestedjesko/majesticrp-rag.git
cd majesticrp-rag
```

### Через Docker Compose

Запустите Docker и выполните в папке проекта

```bash
docker compose up -d --build
docker compose logs -f chat
```

Когда в журнале появится `Application startup complete`, откройте [чат](http://127.0.0.1:8000). При первом вопросе приложение попросит ключ OpenRouter.

Чтобы выйти из журнала, нажмите `Ctrl+C`. Чтобы остановить приложение, выполните `docker compose down`.

### Локально на macOS

Установите Python 3.11, Node.js 20 или новее и npm. Запустите скрипт из папки проекта.

```bash
./start.sh
```

Скрипт установит зависимости, соберёт интерфейс и запросит ключ OpenRouter в терминале. После запуска откройте [чат](http://127.0.0.1:8000). Для остановки нажмите `Ctrl+C`.

В обоих вариантах ключ можно указать заранее. Скопируйте `.env.example` в `.env` и заполните `OPENROUTER_API_KEY` перед запуском.
