<p align="center">
  <a href="https://x.com/viamindev"><img src="docs/images/contact-x.svg" height="44" alt="X · @viamindev"></a> &nbsp;
  <a href="https://t.me/viaminds"><img src="docs/images/contact-telegram.svg" height="44" alt="Telegram · @viaminds"></a> &nbsp;
  <a href="mailto:mail@viamind.agency"><img src="docs/images/contact-email.svg" height="44" alt="mail@viamind.agency"></a>
</p>

<h1 align="center">cgPilot</h1>

<p align="center">
  <strong>Классическая 3D-анимация на открытом ПО.</strong><br>
  Вы ставите кадр. ИИ помогает с рутиной.
</p>

<p align="center">
  <a href="#пайплайн">Пайплайн</a> ·
  <a href="#маршруты">Маршруты</a> ·
  <a href="#быстрый-старт"><strong>Быстрый старт</strong></a> ·
  <a href="README.md" lang="en">English</a>
</p>

<p align="center">
  <a href="docs/images/alder-creek-final.webp"><img src="docs/images/alder-creek-final.webp" width="100%" alt="Чёрная Impala сворачивает к мотелю Alder Creek. На мокром асфальте отражаются красные фонари и тёплый свет окон."></a><br>
  <sub><strong>Alder Creek Motel</strong> &nbsp; · &nbsp; Blender Cycles + EffectCraft</sub>
</p>

**cgPilot — навык для Codex и Claude Code.** Видео не генерируется по промпту. Blender рендерит каждый кадр из 3D-сцены. В ней можно переставить камеру, поправить движение руки или изменить свет, сохранив остальную работу.

ИИ помогает искать модели и текстуры, проверять лицензии, раскладывать файлы по папкам и находить пропущенные кадры. Вы задаёте художественное направление и утверждаете результат.

<p align="center"><sub>Бриф &nbsp;→&nbsp; Компоновка &nbsp;→&nbsp; Модели &nbsp;→&nbsp; Свет и материалы &nbsp;→&nbsp; Риг &nbsp;→&nbsp; Анимация &nbsp;→&nbsp; Рендер и пост &nbsp;→&nbsp; Финальная проверка</sub></p>

## Как собирали шот

<p align="center">
  <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4"><img src="docs/images/alder-creek-breakdown.webp" width="100%" alt="Сборка сцены, сетка, анимация машины, глубина, свечение и маска мокрого асфальта. В конце — готовый шот."></a><br>
  <sub><strong>Разбор шота</strong> &nbsp; · &nbsp; <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4">Смотреть со звуком · MP4 · 34 с</a></sub>
</p>

На переднем плане — отражения задних фонарей, дальше — машины, вывеска и фасад мотеля. За крышей в дымке теряются ряды деревьев. Чтобы мокрый асфальт, дерево и черепица по-разному отражали свет, для каждой поверхности подобрали свои PBR-карты. Цветокоррекцию сделали в EffectCraft.

### Один поворот с двух ракурсов

<p align="center">
  <a href="docs/images/alder-creek-steering.webp"><img src="docs/images/alder-creek-steering.webp" width="55.65%" alt="Вид с места водителя. Во время поворота руки перехватывают руль."></a>
  <a href="docs/images/alder-creek-framing.webp"><img src="docs/images/alder-creek-framing.webp" width="42.4%" alt="Руки и руль сбоку. Оранжевые линии показывают границы поля зрения камеры."></a><br>
  <sub><strong>Глазами водителя</strong> &nbsp; / &nbsp; <strong>Сбоку</strong> с границами кадра</sub>
</p>

Посмотрите, как водитель перехватывает руль. Одна рука принимает нагрузку, другая по инерции продолжает движение и снова ложится на обод. Сбоку легче проверить **положение кисти и контакт пальцев с рулём**, даже когда руки выходят за границы кадра.

## Пайплайн

В **Blender** команда собирает сцену, ставит свет и камеру, анимирует и рендерит шоты. В **EffectCraft** собирает кадр из пассов и корректирует цвет по маскам объектов. За саунд-дизайн и сведение отвечает **SoundCraft**, за монтаж — **FilmCraft**.

Вы утверждаете **бриф, ракурс и готовый шот**. Сцену собирает и правит только ведущий агент **Lead**. Остальные помогают с поиском ассетов и независимо оценивают результат.

**Каждый этап начинается с реальных референсов.** Прежде чем строить, Lead собирает то, что нужно этому этапу: кадры для камеры и мизансцены, фото и размеры каждого ключевого объекта, фото материалов и света, видео движения, целевой грейд и записи звука. Ревьюер подтверждает, что референсы подходят, и только потом начинается работа. Без этого решения этап не закроется.

<p align="center"><a href="docs/images/flow-ru.svg"><picture><source media="(max-width: 640px)" srcset="docs/images/compact-flow-ru-mobile.svg"><img width="94%" src="docs/images/compact-flow-ru.svg" alt="Общая блок-схема от брифа до сдачи шота. Ромбы обозначают выбор, пунктир возвращает к исправлению. Отдельный блок показывает: каждый этап начинается с референсов, принятых ревьюером, а после исправлений кадры снимаются заново."></picture></a></p>

[Развернуть подробную схему](docs/images/flow-ru.svg)

<details>
<summary><strong>Команда и короткая схема</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/stages-ru-compact.svg">
  <img src="docs/images/stages-ru.svg" width="90%" alt="Бриф, компоновка и модели. Свет и материалы идут параллельно с ригом и анимацией. Обе ветки ведут к рендеру и финальной проверке. Scout помогает Lead искать материалы. Reviewer и Motion Reviewer возвращают замечания ведущему. Gatekeeper проверяет отчёты. Скобка под этапами напоминает: каждый начинается с референсов, принятых ревьюером.">
</picture>
</p>

</details>

**Reviewer** оценивает, как выглядит каждый этап: камеру и мизансцену, сначала весь шот, потом отдельные модели, свет и материалы по кадру из финального рендерера, затем рендер, композ и монтаж.

**Motion Reviewer** проверяет всё, что гнётся, вращается и движется. У людей и животных, даже если в кадре одна кисть, — как сгибаются суставы, как распределены веса скиннинга и не отрываются ли пальцы от предмета. У механизмов — где стоят оси, не расходятся ли сцепленные детали и хватает ли зазоров, от дверной петли до рулевого управления и подвески. Он всегда начинает с **реального референса**: видео того же действия с той же скоростью и нагрузкой или характеристик настоящего механизма — и сверяет его с собственным поиском в сети. Пока подходящего референса нет, движение не принимается.

При `FIX` ведущий исправляет дефект и показывает тому же ревьюеру прежний ракурс. При `NEEDS EVIDENCE` добавляет недостающий вид или крупный план. **Gatekeeper** сверяет кадры и заключения с планом проверки. Если что-то пропустили, этап остаётся открытым (`BLOCK`).

<details>
<summary><strong>Какие ИИ-модели выбрать для каждой роли</strong></summary>

| Роль | Codex | Claude Code |
| --- | --- | --- |
| <sub>Lead</sub> | GPT-6.3 Astra<br><sub>persistent</sub> | Opus<br><sub>medium или high</sub> |
| <sub>Scout</sub> | [Astra · medium](agents/cgpilot_scout.toml) | [Sonnet · medium](agents/cgpilot-scout.md) |
| <sub>Reviewer</sub> | [Astra · medium](agents/cgpilot_reviewer.toml) | [Opus · medium](agents/cgpilot-reviewer.md) |
| <sub>Motion Reviewer</sub> | [Astra · high](agents/cgpilot_motion_reviewer.toml) | [Opus · high](agents/cgpilot-motion-reviewer.md) |
| <sub>Gatekeeper</sub> | [Astra · medium](agents/cgpilot_gatekeeper.toml) | [Sonnet · medium](agents/cgpilot-gatekeeper.md) |

[Имена ролей и команды](docs/install.md#roles) · [Выбор и замена моделей](skills/cgpilot/references/models.md)

</details>

### Как отбирают модели и текстуры

Сначала Lead проверяет файлы проекта и общую библиотеку. Если чего-то не хватает, **Scout** с вашего разрешения ищет это в интернете. Для моделей отправная точка — Fab Free, но подойдёт любой доступный источник, от стока до сайта автора. PBR-текстуры Scout подбирает отдельно.

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/assets-ru-compact.svg">
  <img src="docs/images/assets-ru.svg" width="90%" alt="Модели и PBR-текстуры ищут локально, затем через Scout на любых разрешённых сайтах. Проверяют права и пригодность, используют готовое или адаптируют аналог. Моделируют только недостающее. На примере колеса показаны устройство, геометрия, шейдеры и разрешение карт.">
</picture>
</p>

**Почему надпись на шине размыта, хотя текстура в 4K?** Допустим, под надпись отвели восьмую часть ширины карты. Из 4096 пикселей ей досталось 512, а в крупном плане она занимает 800. Поэтому сначала проверяют UV-развёртку и маску надписи. Увеличивать разрешение всех карт колеса незачем.

<details>
<summary><strong>Как проверяют исходник, шейдеры и разрешение карт</strong></summary>

1. **На сайте.** Scout сверяет модель с фото, чертежами и видео. Например, у колеса важно понять, какие детали вращаются вместе со ступицей. Scout проверяет форматы файлов, заявленное разрешение карт и условия лицензии. Права на коммерческий рендер и передачу исходников проверяет отдельно.
2. **В сцене.** Lead открывает копию модели, проверяет масштаб, оси, сетку, модификаторы, нормали и UV. Затем поворачивает колесо до упора в обе стороны и смотрит, не задевает ли шина арку.
3. **В материале.** Lead прослеживает связи от выхода шейдера до каждой карты. Проверяет цветовое пространство, раскладку каналов, направление нормалей, шероховатость и глубину рельефа.
4. **На рендере.** Lead проверяет фактическое разрешение подключённых карт и размер детали в кадре. Reviewer сравнивает блики на резине и металле, ищет швы и проверяет, читается ли маркировка. После правки смотрит тот же фрагмент в масштабе 1:1, затем весь шот.

[Порядок поиска и проверки файлов](skills/cgpilot/references/assets.md#source-order) · [Права на ассеты](skills/cgpilot/references/rights.md)

</details>

## Маршруты

В готовом шоте пропал блик на кузове. Lead сравнивает финальный кадр с исходным рендером **(G1 → G3)**. Если блика нет и там, возвращается к материалу и свету **(D1)**. Если на рендере блик есть, ищет причину в композе **(H2)**. В обоих случаях анимацию оставляют как есть.

<details>
<summary><strong>A · Запрос, бриф и камера</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/a-ru-compact.svg">
  <img src="docs/images/routes/a-ru.svg" width="100%" alt="A1 С чего начнём? A2 На что ориентируемся? A3 Уже знаете, где будут склейки? A4 Бриф можно утвердить? A5 Как проверим ракурс? A6 Композиция готова к ревью?">
</picture>
</p>

</details>

<details>
<summary><strong>B · Поиск ассетов и проверка прав</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/b-ru-compact.svg">
  <img src="docs/images/routes/b-ru.svg" width="100%" alt="B1 Что понадобится для шота? B2 Есть подходящий ассет в проекте или библиотеке? B3 Где продолжить поиск? B4 Подходит ли исходный файл? B5 Можно использовать этот ассет? B6 Чем заменить ассет? B7 Что удалось открыть? B8 Условия и стоимость устраивают? B9 Когда применить карты?">
</picture>
</p>

</details>

<details>
<summary><strong>C · Геометрия и стыки</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/c-ru-compact.svg">
  <img src="docs/images/routes/c-ru.svg" width="100%" alt="C1 Как прошёл импорт? C2 Нужно менять форму? C3 Что изменило сглаживание? C4 Как стыкуются детали? C5 Всё важное видно в кадре? C6 Хватает ракурсов для ревью?">
</picture>
</p>

</details>

<details>
<summary><strong>D · Шейдеры, карты и свет</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/d-ru-compact.svg">
  <img src="docs/images/routes/d-ru.svg" width="100%" alt="D1 Как устроен материал? D2 Правильно ли читаются карты? D3 В кадре хватает детализации? D4 Есть контрольный кадр из финального движка? D5 Что видно на рендере? D6 Сколько пикселей занимает деталь?">
</picture>
</p>

</details>

<details>
<summary><strong>E · Риг и движение</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/e-ru-compact.svg">
  <img src="docs/images/routes/e-ru.svg" width="100%" alt="E1 Нужен ли риг? E2 Что будем анимировать? E3 Как ведёт себя риг в крайних позах? E4 Нужна анимация? E5 Есть пример движения? E6 Что происходит между ключами? E7 Видно движение от начала до конца?">
</picture>
</p>

</details>

<details>
<summary><strong>F · Ревью и повторная проверка</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/f-ru-compact.svg">
  <img src="docs/images/routes/f-ru.svg" width="100%" alt="F1 Всё готово к ревью? F2 Кто проверяет работу? F3 Каков итог ревью? F4 Все проверки подтверждены? F5 Можно повторить проверку? F6 Что делать после трёх раундов? F7 Нужно ваше согласование? F8 Есть кому поручить проверку?">
</picture>
</p>

</details>

<details>
<summary><strong>G · Куда вернуться за правкой</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/g-ru-compact.svg">
  <img src="docs/images/routes/g-ru.svg" width="100%" alt="G1 Что именно не так? G2 Почему объект выглядит неверно? G3 Дефект виден до композа? G4 Что мешает движению? G5 Что изменилось на склейке?">
</picture>
</p>

</details>

<details>
<summary><strong>H · Рендер, композ и сдача</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/h-ru-compact.svg">
  <img src="docs/images/routes/h-ru.svg" width="100%" alt="H1 Что нужно для композа? H2 Тестовый кадр в композе совпал с рендером? H3 Что осталось собрать? H4 Все файлы на месте и параметры верны? H5 Все кадры декодируются? H6 Как смотрится монтаж целиком? H7 Что можно передать заказчику?">
</picture>
</p>

</details>

<details>
<summary><strong>P · Переходы между этапами</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/p-ru-compact.svg">
  <img src="docs/images/routes/p-ru.svg" width="100%" alt="P1 На чём остановились? P2 Что дальше по брифу? P3 Можно переходить к рендеру? P4 Что уже приняли?">
</picture>
</p>

</details>

[Этапы и роли](docs/stages.md) · [Когда повторяют проверку](skills/cgpilot/references/gates.md#returns)

## Быстрый старт

Windows, macOS и Linux · Python 3.11+ · Blender через MCP.

**[Windows · PowerShell](docs/install.md#windows)** — установка навыка и четырёх ролей без прав администратора. В папке репозитория выполните `py -3 install.py codex` или `py -3 install.py claude`. Выберите один способ установки для каждого клиента.

**Claude Code** · скилл и все четыре роли, версия 2.1.275 или новее

```text
/plugin install cgPilot --marketplace viamindev/cgPilot
```

Начните новую сессию и напишите `/cgPilot:cgpilot` и задачу.

**Codex** · скилл

```sh
codex plugin marketplace add viamindev/cgPilot
codex plugin add cgpilot@cgpilot
```

В новой сессии наберите `$`, выберите cgpilot и опишите задачу. Для этапов с проверками добавьте роли из [полной установки](docs/install.md#full-setup-with-all-roles).

**Пример задачи**

> Чёрный седан сворачивает с трассы к мотелю. Дождь слышен до появления машины. Задержи камеру на красных отражениях. Один шот на 6 секунд, 16:9, 4K.

## Планы

- **Симуляции**: одежда, волосы и шерсть, жидкости, частицы вроде дождя, снега и пыли, дым, огонь и разрушения, всё с физически корректным поведением. Каждая пройдёт те же этапы: сначала реальные референсы, затем независимая проверка.
- **Персонажи**: лицевая анимация и липсинк под озвучку. Импорт, чистка и ретаргетинг мокапа, в том числе захват движения по видео.
- **VFX**: трекинг камеры и вписывание CG в отснятое видео. Фотограмметрия и Gaussian splats для сканированных ассетов.
- **Цвет и сдача**: ACES/OCIO и HDR, пресеты сдачи для YouTube, вертикального 9:16 и кино.
- **Рендер**: облачный и пакетный рендер длинных секвенций с оценкой времени и стоимости.
- **Секвенции**: несколько шотов с общими ассетами, непрерывность между шотами, раскадровка и аниматик.
- **DaVinci Resolve**: правила работы для монтажа, цветокоррекции и композа.
- **Примеры**: новые проекты в других жанрах с видео-разборами.

## Документация

[Установка](docs/install.md) · [Этапы и проверки](docs/stages.md) · [Руководство](docs/guide.md) · [Глоссарий](GLOSSARY.md) · [Как помочь](CONTRIBUTING.md)

---

<p align="center">
  <strong>Бесплатные инструменты с открытым кодом</strong><br>
  Blender · EffectCraft · FilmCraft · SoundCraft · Python · FFmpeg
</p>

<p align="center"><sub>
  <a href="LICENSE">Лицензия MIT</a> &nbsp; · &nbsp; <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml">Тесты</a> &nbsp; · &nbsp; <a href="docs/guide.md#tools-and-licenses">Лицензии программ</a> &nbsp; · &nbsp; <a href="docs/guide.md#assets">Права на ассеты</a><br>
  Доступ к ИИ-моделям может быть платным. У каждого ассета своя лицензия.
</sub></p>
