<p align="center">
  <img src="docs/media/cover.jpg" width="100%" alt="Procedural Animation 0.2 — золотой дракон на фоне затмения">
</p>

<p align="center">
  <a href="https://github.com/ai4bordon/procedural-animation/releases/download/v0.2/procedural-animation-v0.2.zip"><strong>Скачать скилл 0.2</strong></a> ·
  <a href="#install">Установка</a> ·
  <a href="#first">Первый ролик</a> ·
  <a href="#scenes">Все сцены</a> ·
  <a href="#limits">Ограничения</a> ·
  <a href="#help">Решение проблем</a>
</p>

# Procedural Animation

**Скилл для Codex и самостоятельная утилита для создания анимации из кода.** Задайте сцену, движение и звук. Получите MP4, зацикленный GIF, постер и проект, в котором можно поправить даже несколько кадров.

Рендер и синтез звука выполняются на вашем компьютере. После установки зависимостей командная строка работает без интернета, ключей API и других скиллов. Для запуска готовых сцен Codex не обязателен.

| Золотой лотос · 420 капель | Серебряный дракон · 1000 капель |
|:---:|:---:|
| [![Бутоны из жидкого золота раскрываются в лотос](docs/media/lotus.gif)](https://github.com/ai4bordon/procedural-animation/releases/download/v0.2/lotus.mp4) | [![Дракон расправляет крылья и взлетает](docs/media/dragon.gif)](https://github.com/ai4bordon/procedural-animation/releases/download/v0.2/dragon.mp4) |
| [MP4 со звуком · 6 с · 1280 × 720](https://github.com/ai4bordon/procedural-animation/releases/download/v0.2/lotus.mp4) | [MP4 со звуком · 3 с · 640 × 360](https://github.com/ai4bordon/procedural-animation/releases/download/v0.2/dragon.mp4) |

> [!NOTE]
> **0.2 — предрелиз.** На Windows x64 опробованы оба вида рендера. На Linux и macOS предусмотрена сборка, но выпуск на них пока не проверялся. Сохраняйте копию проекта перед обновлением.

<a id="install"></a>

## Установка

Для первого 2D-ролика достаточно **Python 3.10+** и зависимостей из [requirements.txt](requirements.txt). На Windows рекомендуем [Python 3.11 x64](https://www.python.org/downloads/). В комплект зависимостей входят Pillow, NumPy и `imageio-ffmpeg`. Если готовый пакет для вашей платформы содержит FFmpeg, устанавливать кодировщик отдельно не потребуется.

**Без Git** скачайте [ZIP предрелиза](https://github.com/ai4bordon/procedural-animation/releases/download/v0.2/procedural-animation-v0.2.zip) и извлеките папку `procedural-animation` в каталог `.agents/skills` вашего профиля. В блоке для своей ОС пропустите только строку `git clone`.

**С Git** воспользуйтесь командами ниже. Они берут фиксированную версию `v0.2`. Окружение Python хранится отдельно от кода скилла.

### Windows · PowerShell

```powershell
$skillDir = Join-Path $env:USERPROFILE ".agents\skills\procedural-animation"
$venvDir = Join-Path $env:USERPROFILE ".venvs\procedural-animation"
git clone --branch v0.2 --depth 1 https://github.com/ai4bordon/procedural-animation.git "$skillDir"
py -3.11 -m venv "$venvDir"
$pythonExe = Join-Path $venvDir "Scripts\python.exe"
$motion = Join-Path $skillDir "scripts\motion.py"
& $pythonExe -m pip install -r "$skillDir\requirements.txt"
& $pythonExe $motion doctor
```

Если вместо команды `py -3.11` у вас доступна `python` подходящей версии, используйте её при создании окружения. Активация через PowerShell не требуется.

<details>
<summary><strong>Linux и macOS · терминал</strong></summary>

```bash
skill_dir="$HOME/.agents/skills/procedural-animation"
venv_dir="$HOME/.venvs/procedural-animation"
git clone --branch v0.2 --depth 1 https://github.com/ai4bordon/procedural-animation.git "$skill_dir"
python3 -m venv "$venv_dir"
python_exe="$venv_dir/bin/python"
motion="$skill_dir/scripts/motion.py"
"$python_exe" -m pip install -r "$skill_dir/requirements.txt"
"$python_exe" "$motion" doctor
```

В примерах для PowerShell заменяйте `& $pythonExe $motion` на `"$python_exe" "$motion"`. Для каждой новой сессии терминала повторите строки с присваиванием переменных.

</details>

### Как понять, что всё готово

`doctor` выводит версию, пути к Python и FFmpeg, поле `cpp` и имена сцен. Если видите `"version": "0.2"` и путь к FFmpeg, начните с `star`. Значение `"cpp": null` допустимо для 2D и фото.

Для **лотоса, дракона и собственной 3D-геометрии** нужен компилятор C++17.

- **Windows x64** — установите [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) с компонентами «Разработка классических приложений на C++», MSVC x64 и Windows SDK. Откройте новый терминал и снова выполните `doctor`. Ожидаемое значение `cpp` — `msvc`.
- **Linux и macOS** — нужен `g++` или `clang++` в PATH. В поле `cpp` появится `cxx`.

Первое обращение к 3D-сцене запускает компиляцию. Библиотека сохраняется в `.native` внутри проекта. Изменения исходников приводят к новой сборке.

<a id="first"></a>

## Первый ролик

### Через Codex

Откройте новый чат и выберите `$procedural-animation`. Например, вставьте этот запрос.

> $procedural-animation Собери 84 голубые и янтарные искры в стеклянную звезду. Сделай вертикальный ролик 640×800 на 4 секунды при 24 кадрах/с. Добавь музыку. Сохрани MP4, GIF и постер.

Если скилл не появился, проверьте, что файл лежит по пути `~/.agents/skills/procedural-animation/SKILL.md` без лишней вложенной папки. Для установки только в один проект можно положить папку скилла в его `.agents/skills/`. [Как Codex находит локальные скиллы](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).

### Через терминал

В том же окне PowerShell перейдите в папку, где хотите сохранить работу. Эта команда создаст 96 кадров и соберёт ролик со звуком.

```powershell
& $pythonExe $motion make work/star --preset star --count 84 --size 640x800 --seconds 4 --fps 24 --poster 85 --out outputs/star
```

| Где искать | Что внутри |
|---|---|
| `outputs/star/film.mp4` | Видео H.264 с дорожкой AAC, если звук включён |
| `outputs/star/preview.gif` | Превью с повтором, до 12 кадров/с |
| `outputs/star/poster.png` | Выбранный кадр в исходном разрешении |
| `outputs/star/manifest.json` | Версия, длительность, разрешение, FPS и номер обложки |
| `work/star/` | Изменяемая сцена, настройки, листы раскадровки, PNG-кадры и состояние рендера |

Для другого выпуска выберите свободную папку `--out`. Прошлый фильм останется на месте.

<a id="scenes"></a>

## Что можно создать

| Сцена | Что движется | С чего начать |
|---|---|---|
| [`star`](assets/scene.py) | Частицы закручиваются и формируют стеклянную звезду | 2D, 640×800, 4 с |
| [`koi`](assets/koi.py) | Карп выпрыгивает из воды на фоне луны | 2D, формат 4:5 |
| [`orca`](assets/orca.py) | Косатка проходит по дуге и скрывается в волнах | 2D, формат 4:5 |
| [`photo`](assets/photo.py) | Камера приближается к снимку, по нему проходит свет | Локальный файл `--image` |
| [`lotus`](assets/native/lotus.cpp) | Капли образуют бутон, лепестки раскрываются | 3D, 1280×720, 6 с |
| [`dragon`](assets/native/dragon.cpp) | Тело собирается из частиц, крылья расправляются, дракон взлетает | 3D, 16:9, 12 с |

### Три примера для PowerShell

Для **фото** замените `portrait.png` на путь к своему снимку. Проект сохранит копию в `source.png`.

```powershell
& $pythonExe $motion make work/photo --preset photo --image "./portrait.png" --size 720x900 --seconds 4 --audio none --out outputs/photo
```

**Золотой лотос** с музыкой и обложкой из кадра 111.

```powershell
& $pythonExe $motion make work/lotus --preset lotus --material gold --count 420 --size 1280x720 --seconds 6 --fps 24 --seed 415 --poster 111 --out outputs/lotus
```

**Серебряный дракон** с тысячей капель. Для короткого варианта из галереи укажите `--size 640x360 --seconds 3 --fps 12 --poster 21`.

```powershell
& $pythonExe $motion make work/dragon --preset dragon --material silver --count 1000 --size 1920x1080 --seconds 12 --fps 24 --poster 168 --out outputs/dragon
```

### Настройки изображения и звука

| Задача | Как настроить |
|---|---|
| Формат и время | `--size 1280x720`, `--seconds 6`, `--fps 24`. Итоговое число кадров округляется до целого |
| Повторяемый разброс частиц | `--seed 415`. В сценах с каплями параметр `--count` задаёт их количество |
| Металл в 3D | `--material gold`, `silver`, `copper` или `teal` |
| Сглаживание 3D | `--supersample 1` для черновика, от 1,33 до 2 для финала. В команде используйте точку |
| Свет и резкость | Поля `exposure`, `roughness`, `bloom` и `sharpness` в `project.json` |
| Звук | `--audio cinematic` для стереомузыки и эффектов, `synth` для простого сопровождения, `none` для тишины или путь к записи |
| Обложка и превью | `--poster 85` выбирает кадр с нумерацией от нуля. `--no-gif` отключает GIF |

В режиме `cinematic` доступны капли, колокол, порыв воздуха, взмах, удар и рык. Для привязки звука к определённому моменту задайте массив `events` в проекте. Например, `["impact", 0.75, 0.6]` добавит удар на отметке 75% длительности с уровнем 0,6. При изменении только звука достаточно повторить экспорт.

## Как сделать собственную сцену

Готовый шаблон задаёт начальную геометрию. Чтобы получить другой сюжет, измените его копию в проекте или попросите Codex сделать это. Например, для механической птицы пригодятся шарниры и перепонки дракона, но форму корпуса, оперение и траекторию полёта нужно задать отдельно.

1. Создайте папку проекта через `init`.
2. Отредактируйте `scene.py` для 2D или `model.cpp` для 3D, а затем `project.json`. Укажите дополнительные файлы сцены в массиве `assets`.
3. Сделайте лист ключевых кадров командой `sheet`. Перед долгим рендером посмотрите, помещается ли объект в кадр и правильно ли соединены движущиеся части.
4. Выполните `render` и `export`. В команде `make` по умолчанию используется звук `cinematic`, в `export` — `synth`.

```powershell
& $pythonExe $motion init work/custom --preset koi --size 640x800 --fps 24 --seconds 4
& $pythonExe $motion sheet work/custom --at "0,20,48,72,95"
& $pythonExe $motion render work/custom
& $pythonExe $motion export work/custom --audio cinematic --poster 48 --out outputs/custom
```

<details>
<summary><strong>Продолжить после остановки или исправить несколько кадров</strong></summary>

Повторный `render` проверяет имеющиеся кадры и пропускает пригодные. Для локальной правки сохраните копию исходников, исправьте нужную фазу движения и задайте границы включительно.

```powershell
& $pythonExe $motion render work/custom --range 33:48
& $pythonExe $motion sheet work/custom --cached --at "32,33,40,48,49"
& $pythonExe $motion export work/custom --audio cinematic --poster 48 --out outputs/custom-revision
```

Резервные копии заменённых PNG хранятся в `history/`. Если меняется весь сюжет, материал или разрешение, создайте отдельную версию проекта, чтобы не смешивать старые и новые кадры.

</details>

<details>
<summary><strong>Собрать фильм из готовых PNG или JPEG</strong></summary>

Подготовьте отдельную папку из 96 изображений 1280×720 с непрерывной нумерацией, например `0000.png` … `0095.png`. Можно начинать с 0 или 1. Для файлов с альфа-каналом сначала задайте фон.

```powershell
& $pythonExe $motion init work/import --size 1280x720 --seconds 4 --fps 24
& $pythonExe $motion ingest work/import ./frames
& $pythonExe $motion sheet work/import --cached --samples 6
& $pythonExe $motion export work/import --audio "./soundtrack.wav" --out outputs/import
```

Короткая запись дополняется тишиной, длинная обрезается. Если требуется исправить импортированный ряд, замените исходные кадры и импортируйте их в новый проект.

</details>

<a id="limits"></a>

## Возможности и границы предрелиза

- **Собственный сюжет.** Утилита принимает команды и файлы сцены. При работе через чат агент пишет или адаптирует код. В готовом наборе шесть сцен. Для нового персонажа нужно описать его форму, движения и связи между частями тела.
- **Работа с фото.** Режим `photo` анимирует камеру и свет. Для мимики, движения лап или крыльев понадобятся отдельные слои и код.
- **Графика.** Рендерер работает на процессоре, использует ортографическую камеру, сетки и расчёт бликов. Капли движутся по заданным траекториям. Трассировка лучей, физическая гидродинамика и автоматическая анатомия в комплект не входят.
- **Размер кадра.** Ширина и высота должны быть чётными. Внутренний буфер 3D ограничен 32 млн пикселей с учётом `--supersample` от 1 до 3. Количество частиц допускается от 1 до 10 000. Для первого просмотра начните с 640×360 и масштаба 1.
- **Время и диск.** Кадры сохраняются в PNG. Двенадцать секунд при 24 кадрах/с дают 288 файлов. Оцените объём по нескольким кадрам. Большое разрешение и сглаживание увеличивают расход памяти.
- **Аудио и GIF.** У режима `cinematic` есть предел 120 секунд. Для более длинной записи выберите `synth`, собственное аудио или `none`. GIF воспроизводится с повтором, а для незаметного стыка начало и конец сцены должны совпадать.
- **Перенос проектов.** Сцены содержат исполняемый код. Используйте доверенные исходники. На другой машине пересоберите 3D-библиотеку из `model.cpp` и `studio.hpp`. Копировать каталог `.native` не нужно.

<a id="help"></a>

## Если что-то не получилось

| Симптом | Что сделать |
|---|---|
| `py` или `python3` не найден | Установите Python 3.10+ и откройте новое окно терминала. На Windows проверьте `py -0p` |
| Не найдены Pillow или NumPy | Запускайте утилиту и установку зависимостей одним интерпретатором из окружения |
| FFmpeg не запускается | Проверьте `doctor`. Укажите полный путь к рабочему FFmpeg в файле `ffmpeg.local` рядом с `SKILL.md`, одной строкой без кавычек. Переменная `MOTION_FFMPEG` имеет высший приоритет |
| Поле `cpp` пустое | Для 3D установите компилятор и повторите `doctor`. Пробный ролик `star` доступен без компилятора |
| Папка выпуска занята | Измените `--out`, например на `outputs/film-02` |
| Сцена изменилась | Для правки одного отрезка примените `render --range`. Для глобальной правки создайте новый проект |
| GIF получился неподвижным | Проверьте движение на разных кадрах через `sheet`. При необходимости соберите фильм с `--no-gif` |

Если проблема повторяется, [создайте задачу](https://github.com/ai4bordon/procedural-animation/issues/new). Приложите версию ОС, версию Python, название сцены, команду и текст ошибки. Замените личные пути в выводе на условные.

## Справочник

[Все команды](references/commands.md) · [Сцена и движение](references/scene.md) · [Геометрия и материалы 3D](references/3d.md) · [Музыка и эффекты](references/audio.md) · [Инструкции для агента](SKILL.md) · [История выпусков](CHANGELOG.md)

Обновление с предрелиза удобно делать в новой папке. Сохраните свои проекты и локальную настройку FFmpeg. Если хотите следить за разработкой, клонируйте ветку `main` без параметра `--branch v0.2`.
