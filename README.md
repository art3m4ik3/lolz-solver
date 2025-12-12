# Lolz.live Challenge Solver

Асинхронное решение для обхода капчи Lolz.live, специально обрабатывающее генерацию куки на основе AES-CBC.

## Установка

```bash
pip install -r requirements.txt
```

## Использование

### Базовый пример

```python
from main import LolzSolver
import asyncio

async def main():
    solver = LolzSolver(debug=True)

    url = "https://lolz.live/"

    print(f"Attempting to solve challenge")
    result = await solver.solve(url)

    if result:
        print(f"Cookie obtained: {result.name}={result.value}")
        print(f"Domain: {result.domain}")
    else:
        print("Failed to solve Lolz challenge")

asyncio.run(main())
```

## API

### `LolzCookie` Dataclass

Представляет полученный куки решения задачи:

- `name`: Имя куки (обычно "\_\_x")
- `value`: Расшифрованное значение куки
- `domain`: Домен куки
- `path`: Путь куки
- `expires`: Временная метка истечения срока действия
- `http_only`: Флаг HTTP Only
- `secure`: Флаг Secure
- `same_site`: Политика SameSite

### Класс `LolzSolver`

#### Методы:

- `solve(url: str)`: Решает задачу для заданного URL, возвращает `LolzCookie` или `None`

## Как это работает

1. Запрашивает HTML страницу главной
2. Ищет скрипт задачи (`/_dfjs/b.js`)
3. Извлекает параметры AES (текст, ключ, IV) из вызова функции `main()` в HTML
4. Расшифровывает payload, используя AES-CBC с извлеченным ключом и IV
5. Обрабатывает пользовательскую схему заполнения (padding), используемую в задаче
6. Возвращает действительный куки `__x`, необходимый для доступа

## Важное замечание

> [!IMPORTANT]
> Используя этот репозиторий или любой связанный с ним код, вы соглашаетесь с [юридическим уведомлением](LEGAL_NOTICE.md). Автор **не несет ответственности за использование этого репозитория и не одобряет его**, а также не несет ответственности за любые копии, форки, повторные загрузки, сделанные другими пользователями, или за что-либо еще, связанное с этим репозиторием.
