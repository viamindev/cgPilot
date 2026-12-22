<picture><source media="(max-width: 640px)" srcset="docs/images/readme/hero-mobile.svg"><img src="docs/images/readme/hero.svg" width="100%" alt="cgPilot — Claude, Codex, Blender, ArtCraft"></picture>

Навык для [Codex](https://openai.com/codex/) и [Claude Code](https://claude.ai/), который помогает ставить шоты в [Blender](https://www.blender.org/) и независимо проверять композицию, шейдинг и движение.

[**Установка**](#быстрый-старт) &nbsp; / &nbsp; [Этапы](#пайплайн) &nbsp; / &nbsp; [Разбор](#как-собирали-шот) &nbsp; / &nbsp; [English](README.md)

<p><a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4"><img src="docs/images/alder-creek-final.webp" width="100%" alt="Чёрная Impala сворачивает к мотелю Alder Creek. На мокром асфальте отражаются красные фонари и тёплый свет окон."></a><br>
<sub><strong>Alder Creek Motel</strong> · Cycles + EffectCraft · <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4">Разбор 00:34</a></sub></p>

## Пайплайн

<p align="center">
  <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4"><img src="docs/images/alder-creek-breakdown.webp" width="100%" alt="Сборка сцены, сетка, анимация машины, глубина, свечение и маска мокрого асфальта. В конце — готовый шот."></a><br>
  <sub><strong>Alder Creek Motel</strong> &nbsp; · &nbsp; <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4">Смотреть со звуком · MP4 · 34 с</a></sub>
</p>

Сцену в Blender правит Lead. Scout ищет ассеты и проверяет лицензии. Два ревьюера оценивают кадр и движение. Gatekeeper проверяет результаты в четырёх ключевых точках.

<a href="docs/images/flow-ru.svg"><picture><source media="(max-width: 760px)" srcset="docs/images/readme/pipeline-ru-mobile.svg"><img src="docs/images/readme/pipeline-ru.svg" width="100%" alt="От брифа и лейаута к моделям. Лукдев идёт параллельно с ригом и анимацией. Обе ветки сходятся на Finish, затем финальное ревью. Критерии приёмки перечислены ниже."></picture></a>

[**Все развилки и возвраты**](docs/images/flow-ru.svg) · [Проверки](docs/stages.md) · [Маршруты](#маршруты)

**Замысел** объединяет бриф и постановку кадра. **Визуальная часть** охватывает модели, материалы и свет. **Движение** включает риг и анимацию. **Сдача** объединяет постобработку и финальный просмотр. Вы утверждаете бриф вместе с камерой, перед полным рендером — свет и анимацию, затем готовую работу.

**Что проверяют заново?** Если открыть Lookdev для правки шейдера, пройденные Finish и Final review получат статус `stale`. Риг и анимация сохранят статус. Возврат к Models затронет обе ветки.

[Зависимости в коде](skills/cgpilot/scripts/stage.py)

<details>
<summary><strong>Критерии приёмки по этапам</strong></summary>

| Этап | Что проверяют на ревью |
| --- | --- |
| Brief | Задачу, референсы и допущения |
| Layout | Камеру, масштаб прокси, тайминг, состав кадра и черновой кадр со светом рядом с референсом |
| Models | Шесть фиксированных ракурсов и сетку каждого ключевого объекта, новый кадр со светом и кропы зон, например неба и земли |
| Lookdev | Материалы и свет по отдельности в финальном рендерере |
| Rig и Animation | Оси вращения, пределы хода, веса скиннинга и контакты на всём диапазоне движения |
| Finish и Final review | Одинаковые кадры до и после композа, затем весь шот на скорости воспроизведения |

Весь кадр, ключевые объекты, зоны, свет и материалы должны набрать не меньше 7/10. Согласиться на меньшее может только автор проекта.

В каждой группе одна итоговая проверка. Ненужные шаги можно пропустить, указав причину. Для остальных сохраняются материалы и решения ревьюеров.

</details>

<details>
<summary><strong>Инструменты и референсы</strong></summary>

В **Blender** команда собирает сцену, ставит свет и камеру, анимирует и рендерит шоты. В **EffectCraft** собирает кадр из пассов и корректирует цвет по маскам объектов. За саунд-дизайн и сведение отвечает **SoundCraft**, за монтаж — **FilmCraft**.

**На этапах от Layout до Finish сначала проверяют референсы.** Прежде чем строить, Lead собирает то, что нужно этому этапу: кадры для камеры и мизансцены, фото и размеры каждого ключевого объекта, фото материалов и света, видео движения, целевой грейд и записи звука. Ревьюер подтверждает, что референсы подходят, и только потом начинается работа. Без этого решения этап не закроется.

[Подробная схема](docs/images/flow-ru.svg) · [Роли](docs/install.md#roles) · [Передача в композ](skills/cgpilot/references/layout.md#render-and-compositing-handoff)

</details>

<details>
<summary><strong>Ревью и повторные проверки</strong></summary>

**Reviewer** оценивает, как выглядит каждый этап: камеру и мизансцену, сначала весь шот, потом отдельные модели, свет и материалы по кадру из финального рендерера, затем рендер, композ и монтаж.

**Motion Reviewer** проверяет всё, что гнётся, вращается и движется. У людей и животных, даже если в кадре одна кисть, — как сгибаются суставы, как распределены веса скиннинга и не отрываются ли пальцы от предмета. У механизмов — где стоят оси, не расходятся ли сцепленные детали и хватает ли зазоров, от дверной петли до рулевого управления и подвески. Он всегда начинает с **реального референса**: видео того же действия с той же скоростью и нагрузкой или характеристик настоящего механизма — и сверяет его с собственным поиском в сети. Пока подходящего референса нет, движение не принимается.

При `FIX` ведущий устраняет причину дефекта. При `NEEDS EVIDENCE` показывает недостающий ракурс. После двух раундов повторные мелкие замечания `MINOR` остаются в отчёте. Остальные спорные вопросы решает автор. Независимую работу можно продолжать.

</details>

<details>
<summary><strong>Модели ИИ по ролям</strong></summary>

| Роль | Codex | Claude Code |
| --- | --- | --- |
| <sub>Lead</sub> | GPT-6.3 Astra<br><sub>persistent</sub> | Opus 5.6<br><sub>medium или high</sub> |
| <sub>Scout</sub> | [Astra · medium](agents/cgpilot_scout.toml) | [Sonnet · medium](agents/cgpilot-scout.md) |
| <sub>Reviewer</sub> | [Astra · medium](agents/cgpilot_reviewer.toml) | [Opus 5.6 · medium](agents/cgpilot-reviewer.md) |
| <sub>Motion Reviewer</sub> | [Astra · high](agents/cgpilot_motion_reviewer.toml) | [Opus 5.6 · high](agents/cgpilot-motion-reviewer.md) |
| <sub>Gatekeeper</sub> | [Astra · medium](agents/cgpilot_gatekeeper.toml) | [Sonnet · medium](agents/cgpilot-gatekeeper.md) |

[Имена ролей и команды](docs/install.md#roles) · [Выбор и замена моделей](skills/cgpilot/references/models.md)

</details>

<details>
<summary><strong>Как отбирают модели и текстуры</strong></summary>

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

</details>

## Как собирали шот

[Финальный кадр](docs/images/alder-creek-final.webp) &nbsp; · &nbsp; Blender Cycles + EffectCraft

**Куда пропало отражение задних фонарей на асфальте?** Сравните один и тот же кадр в beauty из Cycles и в финальном композе. Если отражение есть в beauty, проверьте маску дороги и грейд в EffectCraft. Если его нет, проверьте шероховатость асфальта и свет в Blender.

<details>
<summary><strong>Пример задачи на правку · SH010</strong></summary>

> **Пример правки** · На мокром асфальте пропало отражение задних фонарей. Сравни beauty из Cycles и композ на кадре 108. Если в beauty отражение есть, проверь маску дороги и грейд в EffectCraft. Если его нет, проверь roughness асфальта и свет в Blender. Сохрани утверждённую камеру и анимацию. Покажи кроп 1:1 и полный кадр до и после правки.

</details>

### Контакт рук с рулём

<p align="center">
  <a href="docs/images/alder-creek-steering.webp"><img src="docs/images/alder-creek-steering.webp" width="55.65%" alt="Вид с места водителя. Во время поворота руки перехватывают руль."></a>
  <a href="docs/images/alder-creek-framing.webp"><img src="docs/images/alder-creek-framing.webp" width="42.4%" alt="Руки и руль сбоку. Оранжевые линии показывают границы поля зрения камеры."></a><br>
  <sub><strong>Глазами водителя</strong> &nbsp; / &nbsp; <strong>Сбоку</strong> с границами кадра</sub>
</p>

С позиции водителя читается момент перехвата. Боковой ракурс позволяет проверить разворот запястья и заметить скольжение пальцев по ободу за границами кадра.

## Быстрый старт

Windows, macOS или Linux, Python 3.11+ и [подключение Blender через MCP](https://pypi.org/project/mcp-for-blender/). Для независимого ревью выберите [полную установку](docs/install.md#full-setup-with-all-roles) или плагин Claude Code. Используйте один способ установки на клиент.

<details>
<summary><strong>Windows · одна команда PowerShell</strong></summary>

Установите Python 3.11+ и скопируйте одну строку для своего клиента. Все четыре роли входят в комплект. Git и права администратора не нужны.

**Codex**

```powershell
python -I -c "import hashlib,sys,tempfile,runpy,urllib.request as u; from pathlib import Path; b=u.urlopen('https://github.com/viamindev/cgPilot/releases/download/v0.6.1/cgpilot.pyz',timeout=30).read(); hashlib.sha256(b).hexdigest()=='73199e1d9b1682f445590c741ca52ec3ceb534c9cf0cc21fc25b39a8ea82aad3' or sys.exit('SHA-256 mismatch'); d=tempfile.TemporaryDirectory(); p=Path(d.name)/'cgpilot.pyz'; p.write_bytes(b); runpy.run_path(str(p),run_name='__main__'); d.cleanup()" codex
```

**Claude Code**

```powershell
python -I -c "import hashlib,sys,tempfile,runpy,urllib.request as u; from pathlib import Path; b=u.urlopen('https://github.com/viamindev/cgPilot/releases/download/v0.6.1/cgpilot.pyz',timeout=30).read(); hashlib.sha256(b).hexdigest()=='73199e1d9b1682f445590c741ca52ec3ceb534c9cf0cc21fc25b39a8ea82aad3' or sys.exit('SHA-256 mismatch'); d=tempfile.TemporaryDirectory(); p=Path(d.name)/'cgpilot.pyz'; p.write_bytes(b); runpy.run_path(str(p),run_name='__main__'); d.cleanup()" claude
```

Начните новый сеанс. [Установка, обновления и подключение Blender](docs/install.md#windows)

</details>

<details>
<summary><strong>Codex</strong></summary>

Выполните в терминале.

```sh
codex plugin marketplace add viamindev/cgPilot
codex plugin add cgpilot@cgpilot
```

В новой сессии наберите `$`, выберите **cgpilot** и добавьте бриф шота. Плагин устанавливает только навык. Для независимых проверок [добавьте четыре роли](docs/install.md#full-setup-with-all-roles).

</details>

<details>
<summary><strong>Claude Code</strong></summary>

Выполните в Claude Code версии 2.1.354 или новее. Плагин включает все четыре роли.

```text
/plugin install cgPilot --marketplace viamindev/cgPilot
```

Откройте новую сессию и после `/cgPilot:cgpilot` добавьте бриф шота.

</details>

## Маршруты

<details>
<summary><strong>Раскрыть девять схем решений</strong></summary>

В готовом шоте пропал блик на кузове. Lead сравнивает финальный кадр с исходным рендером **(G1 → G3)**. Если блика нет и там, возвращается к материалу и свету **(D1)**. Если на рендере блик есть, ищет причину в композе **(H2)**. В обоих случаях анимацию оставляют как есть.

<details>
<summary><strong>A · Запрос, бриф и камера</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/a-ru-compact.svg">
  <img src="docs/images/routes/a-ru.svg" width="100%" alt="A1 С чего начнём? A2 На что ориентируемся? A3 Уже знаете, где будут склейки? A4 Бриф готов? A5 Как проверим ракурс? A6 Композиция готова к ревью?">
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
  <img src="docs/images/routes/f-ru.svg" width="100%" alt="F1 Всё готово к ревью? F2 Кто проверяет работу? F3 Каков итог ревью? F4 Все проверки подтверждены? F5 Можно повторить проверку? F6 Что делать после двух раундов? F7 Нужно ваше согласование? F8 Есть кому поручить проверку?">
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

</details>

## Планы

<details>
<summary><strong>Что планируем добавить</strong></summary>

- **Симуляции**: одежда, волосы и шерсть, жидкости, частицы вроде дождя, снега и пыли, дым, огонь и разрушения, всё с физически корректным поведением. Каждая пройдёт те же этапы: сначала реальные референсы, затем независимая проверка.
- **Персонажи**: лицевая анимация и липсинк под озвучку. Импорт, чистка и ретаргетинг мокапа, в том числе захват движения по видео.
- **VFX**: трекинг камеры и вписывание CG в отснятое видео. Фотограмметрия и Gaussian splats для сканированных ассетов.
- **Цвет и сдача**: ACES/OCIO и HDR, пресеты сдачи для YouTube, вертикального 9:16 и кино.
- **Рендер**: облачный и пакетный рендер длинных секвенций с оценкой времени и стоимости.
- **Секвенции**: несколько шотов с общими ассетами, непрерывность между шотами, раскадровка и аниматик.
- **DaVinci Resolve**: правила работы для монтажа, цветокоррекции и композа.
- **Примеры**: новые проекты в других жанрах с видео-разборами.

</details>

## Документация

[Установка](docs/install.md) · [Этапы и проверки](docs/stages.md) · [Руководство](docs/guide.md) · [Глоссарий](GLOSSARY.md) · [Как помочь](CONTRIBUTING.md)

---

<p align="center">
  <strong>Бесплатные инструменты с открытым кодом</strong><br>
  Blender · <a href="https://getartcraft.dev/">ArtCraft</a> (EffectCraft · FilmCraft · SoundCraft) · Python · FFmpeg
</p>

<p align="center"><sub>
  <a href="LICENSE">Лицензия MIT</a> &nbsp; · &nbsp; <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml">Тесты</a> &nbsp; · &nbsp; <a href="docs/guide.md#tools-and-licenses">Лицензии программ</a> &nbsp; · &nbsp; <a href="docs/guide.md#assets">Права на ассеты</a><br>
  Доступ к ИИ-моделям может быть платным. У каждого ассета своя лицензия.
</sub></p>

<p align="center">
  <a href="https://x.com/viamindev"><img src="docs/images/contact-x.svg" height="44" alt="X · @viamindev"></a> &nbsp;
  <a href="https://t.me/viaminds"><img src="docs/images/contact-telegram.svg" height="44" alt="Telegram · @viaminds"></a> &nbsp;
  <a href="mailto:mail@viamind.agency"><img src="docs/images/contact-email.svg" height="44" alt="mail@viamind.agency"></a>
</p>
